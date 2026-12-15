"""离线检查团队规则的关键约束。反向用例只修改内存中的文档。"""

import re
import unittest
from collections import Counter
from pathlib import Path


PACKAGE = Path(__file__).resolve().parents[1] / "skills" / "project-development-standard"

# 基于 3.0.0 的逐项等级，不用总数替代具体编号，也不禁止以后增加规则。
JAVA_LEVELS = {
    f"R{group}.{number}": "强制"
    for group, last in enumerate((11, 9, 6, 8, 3, 3, 2, 2, 4), start=1)
    for number in range(1, last + 1)
}
JAVA_LEVELS["R1.7a"] = "强制"
JAVA_LEVELS["R2.5"] = "团队强制"
for rule in ("R1.9", "R1.11", "R2.5a", "R2.9", "R5.3", "R6.2", "R8.2", "R9.3", "R9.4"):
    JAVA_LEVELS[rule] = "推荐"


def java_errors(text):
    rules = re.findall(r"^- \*\*(R\d+\.\d+[a-z]?)【([^】]+)】", text, re.MULTILINE)
    counts = Counter(name for name, _ in rules)
    levels = dict(rules)
    errors = [f"{name} 重复" for name, count in counts.items() if count > 1]
    for name, expected in JAVA_LEVELS.items():
        actual = levels.get(name, "缺失")
        if actual != expected:
            errors.append(f"{name} 应为{expected}，实际{actual}")
    return errors


# 单条约束的关键条件须同时出现，不能从相邻规则中拼凑。
CLAUSES = {
    "SKILL": {
        "团队入口": ("[团队规则](team/team-policy.md)", "必读“怎么判定”和“内部补充”"),
        "接口必读": ("设计、开发、评审或编写接口文档时",
                    "必读[接口路径与契约](references/coding-standard.md#http-接口路径与契约)"),
        "代码必读": ("必读[代码任务](references/change-workflows.md#代码任务)",
                    "完整[编码规范](references/coding-standard.md)"),
        "Java 必读": ("必读[后端规范](references/java-backend.md)", "注释", "单元测试", "兼容性与交付"),
        "安全必读": ("必读[通则及命中项](references/code-security.md)", "S2 认证", "S7 敏感数据"),
        "高影响变更": ("[链路检查](references/sensitive-chains.md)", "最终消费方"),
        "采集必读": ("读完整[日志规范](references/logging.md)", "安全通则与 S7", "核对消费者"),
        "开发基线": ("独立开发首次编辑前", "[创建与复用](references/git-workflow.md#创建与复用)"),
        "手动 CR": ("仅明确要求", "单独点名 `$code-review` 只做独立审查", "不生成开发 CR"),
    },
    "team/team-policy": {
        "例外授权": ("仅在可核实的团队授权范围内", "依据和批准记录"),
    },
    "references/java-backend": {
        "缩进": ("R1.1【强制】", "4 个空格缩进", "禁止 Tab"),
        "行宽": ("R1.3【强制】", "最多 120 个字符", "多缩进 8 个空格"),
        "模型注释": ("R2.5【团队强制】", "DTO、VO、PO 每个字段用中文", "可空性、默认值"),
        "异常传播": ("R4.1【强制】", "保留完整因果链", "脱敏摘要", "不改变原异常传播"),
        "对外错误码": ("码值、含义和触发条件全部冻结", "只增不删", "必须经过接口兼容性评审"),
    },
    "references/coding-standard": {
        "方法长度": ("严格限制在 80 行以内", "获确认后再拆分"),
        "接口命名": ("新路径【强制】", "新增静态路径段禁止使用横杠", "lowerCamelCase"),
        "接口兼容": ("禁止仅为统一命名改写已发布路径", "文档如实记录实际路径"),
        "兼容入口": ("须确认无调用、完成迁移且获批后才清理", "证据或授权不足时保留原行为"),
        "存量回归": ("都必须补充存量回归测试", "相邻边界", "修复须能复现原问题并验证修复结果"),
        "测试限时": ("后台单元测试命令显式限时", "最长 60 秒", "超时记录为未完成"),
    },
    "references/git-workflow": {
        "远端基线": ("首次编辑前确认目标远端", "逐仓用允许的 fetch 获取远端最新主干", "记录各自提交 SHA"),
        "起点": ("从核实的远端跟踪引用新建并切换", "不以本地主干或当前 HEAD"),
        "续做": ("沿用原开发分支", "不重建、不重置、不自动合入主干"),
        "保护分支": ("禁止在主干、测试或上线分支直接开发",),
        "跨服务": ("同一需求跨服务使用同名分支", "后续接入的服务也不另换日期"),
    },
    "references/logging": {
        "采集契约": ("未经确认不得改变采集契约", "防漏计和防双计"),
        "禁记凭据": ("密码、密钥、token、Cookie、验证码", "一律禁记"),
    },
    "references/sensitive-chains": {
        "最终消费": ("验证要覆盖最终消费", "反向用例"),
        "禁止回退": ("不会绕过明确拒绝", "不能因签名非法、身份不匹配或凭据已撤销而自动回退放行"),
    },
}


def clause_errors(name, text):
    # 区分 Markdown 段落与列表项，允许正文折行。示例不能替代规范。
    prose = re.sub(r"(?ms)^```[^\n]*\n.*?^```[ \t]*$", "\n\n", text)
    blocks = re.split(r"\n(?:[ \t]*\n|(?=[ \t]*(?:[-*+] |\d+\. )))", prose)
    items = ["".join(line.strip() for line in block.splitlines()) for block in blocks]
    return [label for label, required in CLAUSES[name].items()
            if not any(all(term in item for term in required) for item in items)]


class RuleIntegrityTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.documents = {name: (PACKAGE / (name + ".md")).read_text(encoding="utf-8")
                         for name in CLAUSES}

    def test_java_rules_keep_individual_levels(self):
        self.assertEqual(java_errors(self.documents["references/java-backend"]), [])

    def test_critical_clauses(self):
        for name, text in self.documents.items():
            with self.subTest(file=name):
                self.assertEqual(clause_errors(name, text), [])

    def test_missing_requirements_are_detected(self):
        for name, label, needle in [
            ("references/java-backend", "模型注释", "R2.5【"),
            ("references/git-workflow", "远端基线", "fetch 获取远端最新主干"),
            ("references/coding-standard", "存量回归", "必须补充存量回归测试"),
            ("references/coding-standard", "接口命名", "新增静态路径段禁止使用横杠"),
            ("references/coding-standard", "接口兼容", "禁止仅为统一命名改写已发布路径"),
            ("SKILL", "接口必读", "必读[接口路径与契约]"),
            ("SKILL", "安全必读", "必读[通则及命中项]"),
        ]:
            with self.subTest(rule=label):
                text = self.documents[name]
                altered = "\n".join(line for line in text.splitlines() if needle not in line)
                self.assertIn(label, clause_errors(name, altered))

    def test_api_naming_downgrade_is_detected_even_with_examples_present(self):
        name = "references/coding-standard"
        for before, after in [("新路径【强制】", "新路径【推荐】"),
                              ("禁止使用横杠", "建议避免使用横杠")]:
            with self.subTest(change=after):
                altered = self.documents[name].replace(before, after)
                self.assertIn("接口命名", clause_errors(name, altered))

    def test_downgrade_and_duplicate_are_detected_even_with_rule_ids_present(self):
        java = self.documents["references/java-backend"]
        weakened = java.replace("R4.1【强制】", "R4.1【推荐】")
        self.assertTrue(any("R4.1" in err for err in java_errors(weakened)))
        self.assertIn("R2.5 重复", java_errors(java + "\n- **R2.5【团队强制】重复**"))

    def test_other_items_and_examples_cannot_mask_missing_requirement(self):
        text = self.documents["references/java-backend"]
        term = "可空性、默认值"
        altered = text.replace(term, "", 1).replace("- **R2.5a", f"- {term}\n- **R2.5a")
        altered += "\n```text\nR2.5【团队强制】DTO、VO、PO 每个字段用中文注明可空性、默认值\n```\n"
        self.assertIn("模型注释", clause_errors("references/java-backend", altered))


if __name__ == "__main__":
    unittest.main()
