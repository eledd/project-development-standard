"""从实际分发模板构造联调文档，校验成功、失败及不泄露报文的行为。"""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SKILL = Path(__file__).resolve().parents[1] / "skills" / "project-development-standard"
TEMPLATE = (SKILL / "assets/templates/api.html").read_text(encoding="utf-8")


class ApiHtmlTest(unittest.TestCase):
    def check(self, html, expected):
        with tempfile.TemporaryDirectory() as tmp:
            file = Path(tmp) / "接口 文档.html"
            file.write_text(html, encoding="utf-8")
            result = subprocess.run(
                [sys.executable, "-B", str(SKILL / "scripts/check_api_html.py"), str(file)],
                text=True, capture_output=True, check=False)
        self.assertEqual(result.returncode, expected, result.stderr or result.stdout)
        self.assertNotIn("private_sample", result.stdout + result.stderr)
        return result.stdout

    def test_offline_template(self):
        self.assertNotRegex(TEMPLATE, r'(src|href)="https?://')
        self.assertIn("JSON 示例 7 个", self.check(TEMPLATE, 0))
        self.assertIn("接口文档交付", (SKILL / "SKILL.md").read_text(encoding="utf-8"))

    def test_reject_invalid_or_unformatted_json(self):
        for sample in ('{"a":1,}', '{"a":1,"a":2}', '/*private_sample*/{}',
                       '{\n    "a": NaN\n}', '{\n  "a": 1\n}', '“a”: 1'):
            with self.subTest(sample=sample):
                self.check(f'<pre><code data-example="test">{sample}</code></pre>', 1)

    def test_links_and_identifiers(self):
        for suffix in ('<a href="#missing">失效</a>', '<p id="flow"></p>',
                       '<pre><code data-example="booking-request">{}</code></pre>',
                       '<pre><code>{}</code></pre>', '<pre>{}</pre>'):
            with self.subTest(suffix=suffix):
                self.check(TEMPLATE + suffix, 1)

    def test_embedded_string_and_path(self):
        for value in ('"private_sample"', 'null', '{}'):
            self.check(TEMPLATE.replace(r'"{\"projector\":true}"', value), 1)
        self.check(TEMPLATE.replace('data-json-string="data.options"',
                                    'data-json-string="data.notFound"'), 1)

    def test_form_and_normal_text_do_not_require_json(self):
        self.check('<pre><code>count=2&amp;sort=time</code></pre>', 0)
        self.check('<pre><code data-example="str">"a &amp; b"</code></pre>', 0)
