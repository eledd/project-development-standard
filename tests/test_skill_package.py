"""在临时安装目录验证分发包，不写用户级 skills 或依赖业务仓库。"""

import re
import shutil
import tempfile
import unittest
from pathlib import Path
from urllib.parse import unquote, urlsplit


SOURCE = Path(__file__).resolve().parents[1] / "skills" / "project-development-standard"
EXPECTED_FILES = {
    "SKILL.md", "agents/openai.yaml", "LICENSE.txt",
    "references/change-workflows.md", "references/sensitive-chains.md",
    "references/coding-standard.md", "references/java-backend.md",
    "references/documentation.md", "references/git-workflow.md",
    "references/code-security.md", "references/development-cr.md",
    "references/java-design-review.md", "references/java-rectification.md",
    "references/logging.md", "references/logging-examples.md", "references/release.md",
    "team/team-policy.md", "scripts/check_branch_name.py", "scripts/check_changes.py",
    "assets/templates/feature.md", "assets/templates/api.md",
    "assets/templates/api.html", "scripts/check_api_html.py",
    "assets/templates/design.md", "assets/templates/review.md",
}


def section_anchors(document):
    """识别包内普通 Markdown 标题，包括编号和中英文混排标题。"""
    headings = re.findall(r"^#{1,6} (.+)$", document, re.MULTILINE)
    return {re.sub(r"[^\w -]", "", heading.strip().lower()).replace(" ", "-")
            for heading in headings}


def reference_errors(root):
    """从入口遍历文档链接，检查安装后缺失的引用及逃逸到包外的依赖。"""
    root = root.resolve()
    pending = [root / "SKILL.md"]
    visited = set()
    errors = []
    while pending:
        file = pending.pop()
        if file in visited:
            continue
        visited.add(file)
        text = file.read_text(encoding="utf-8")
        for target in re.findall(r"\[[^]]*\]\(([^)\s]+)\)", text):
            url = urlsplit(target)
            if url.scheme or url.netloc:
                errors.append("运行说明不应依赖外部链接: " + target)
                continue
            resolved = (file.parent / unquote(url.path)).resolve() if url.path else file
            if root.resolve() not in resolved.parents and resolved != root.resolve():
                errors.append("引用逃逸到安装包外: " + target)
            elif not resolved.is_file():
                errors.append("引用缺失: " + target)
            elif resolved.suffix == ".md":
                if url.fragment:
                    document = resolved.read_text(encoding="utf-8")
                    if unquote(url.fragment) not in section_anchors(document):
                        errors.append("参考章节缺失: " + target)
                pending.append(resolved)
    return visited, errors


class SkillPackageTest(unittest.TestCase):
    """模拟仅安装 Skill 子目录后的文件可用性。"""

    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = (Path(temporary.name) / SOURCE.name).resolve()
        shutil.copytree(SOURCE, self.root)

    def test_installation_is_complete_without_project_or_repository_root(self):
        actual = {str(path.relative_to(self.root)) for path in self.root.rglob("*")
                  if path.is_file()}
        self.assertEqual(actual, EXPECTED_FILES)
        self.assertEqual(reference_errors(self.root)[1], [])

    def test_version_matches_readme_and_latest_changelog_entry(self):
        repository = SOURCE.parents[1]
        entry = (self.root / "SKILL.md").read_text(encoding="utf-8")
        readme = (repository / "README.md").read_text(encoding="utf-8")
        changelog = (repository / "CHANGELOG.md").read_text(encoding="utf-8")
        versions = re.findall(r'^  version: "(\d+\.\d+\.\d+)"$', entry, re.MULTILINE)
        self.assertEqual(len(versions), 1)
        self.assertEqual(re.findall(r"当前版本 `([\d.]+)`", readme), versions)
        self.assertEqual(re.findall(r"^## ([\d.]+)$", changelog, re.MULTILINE)[:1], versions)

    def test_logging_rules_share_one_reference(self):
        target = self.root / "references/logging.md"
        for name in ("SKILL.md", "references/coding-standard.md",
                     "references/java-backend.md", "references/code-security.md"):
            file = self.root / name
            links = re.findall(r"\[[^]]*\]\(([^)\s]+)\)", file.read_text(encoding="utf-8"))
            self.assertIn(target, {(file.parent / urlsplit(link).path).resolve()
                                   for link in links}, name)

    def test_git_rule_is_linked_from_entrypoint_and_code_delivery(self):
        # 入口和代码交付应指向同一规则，防止合并要求在两处独立演变。
        target = self.root / "references/git-workflow.md"
        for name in ("SKILL.md", "references/coding-standard.md"):
            file = self.root / name
            links = re.findall(r"\[[^]]*\]\(([^)\s]+)\)", file.read_text(encoding="utf-8"))
            resolved = {(file.parent / url.path).resolve()
                        for url in map(urlsplit, links) if unquote(url.fragment) == "纯-git-操作"}
            self.assertEqual(resolved, {target}, name)

    def test_numbered_and_mixed_case_sections_use_rendered_anchors(self):
        with (self.root / "SKILL.md").open("a", encoding="utf-8") as file:
            file.write("\n## 3. Git 发布\n\n[有效](#3-git-发布)\n[无效](#3-git-交付)\n")
        self.assertEqual(reference_errors(self.root)[1], ["参考章节缺失: #3-git-交付"])

    def test_every_reference_is_discoverable_from_entrypoint(self):
        visited, errors = reference_errors(self.root)
        self.assertEqual(errors, [])
        # 安装包内的每份规范都必须能从唯一入口找到，不能只随包分发却永远不被读取。
        expected = {self.root / name for name in EXPECTED_FILES if name.endswith(".md")}
        self.assertEqual(visited, expected)

    def test_each_bundled_standard_is_required_by_reference_graph(self):
        standards = sorted(
            name for name in EXPECTED_FILES
            if name.startswith(("references/", "team/")) and name.endswith(".md")
        )
        for name in standards:
            with self.subTest(standard=name):
                file = self.root / name
                content = file.read_text(encoding="utf-8")
                file.unlink()
                self.assertTrue(any("引用缺失" in error
                                    for error in reference_errors(self.root)[1]))
                file.write_text(content, encoding="utf-8")

    def test_missing_reference_is_detected(self):
        (self.root / "references/change-workflows.md").unlink()
        self.assertTrue(any("引用缺失" in error for error in reference_errors(self.root)[1]))

    def test_existing_external_file_cannot_mask_escaped_dependency(self):
        external = self.root.parent / "outside.md"
        external.write_text("# 外部文件\n", encoding="utf-8")
        with (self.root / "SKILL.md").open("a", encoding="utf-8") as file:
            file.write("\n[不应依赖的规则](../outside.md)\n")
        self.assertTrue(any("逃逸" in error for error in reference_errors(self.root)[1]))

    def test_missing_section_is_detected(self):
        with (self.root / "SKILL.md").open("a", encoding="utf-8") as file:
            file.write("\n[缺失章节](references/change-workflows.md#没有该章节)\n")
        self.assertTrue(any("章节缺失" in error for error in reference_errors(self.root)[1]))

    def test_external_runtime_dependency_is_detected(self):
        with (self.root / "SKILL.md").open("a", encoding="utf-8") as file:
            file.write("\n[远程规则](https://example.com/rules.md)\n")
        self.assertTrue(any("不应依赖外部链接" in error
                            for error in reference_errors(self.root)[1]))

    def test_symlink_cannot_escape_package(self):
        external = self.root.parent / "external.md"
        external.write_text("# 外部规则\n", encoding="utf-8")
        (self.root / "references/escaped.md").symlink_to(external)
        with (self.root / "SKILL.md").open("a", encoding="utf-8") as file:
            file.write("\n[错误引用](references/escaped.md)\n")
        self.assertTrue(any("逃逸" in error for error in reference_errors(self.root)[1]))

    def test_cyclic_references_terminate_without_losing_documents(self):
        file = self.root / "references/change-workflows.md"
        with file.open("a", encoding="utf-8") as output:
            output.write("\n[返回入口](../SKILL.md)\n")
        visited, errors = reference_errors(self.root)
        self.assertEqual(errors, [])
        self.assertIn(file, visited)
        self.assertIn(self.root / "SKILL.md", visited)


if __name__ == "__main__":
    unittest.main()
