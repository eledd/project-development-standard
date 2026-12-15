"""离线校验接口模板的页内链接与 JSON 示例，不输出报文内容。"""

import argparse
import json
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote


def distinct_keys(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("重复字段")
    return result


def reject_constant(_):
    raise ValueError("非法 JSON 常量")


def parse_json(text):
    return json.loads(text, object_pairs_hook=distinct_keys, parse_constant=reject_constant)


def check_sample(text, paths):
    """校验复制的原文，只解析文档显式标记的内嵌 JSON 字符串。"""
    try:
        value = parse_json(text)
    except ValueError:
        return "JSON 语法错误、重复字段或非法常量"
    try:
        formatted = json.dumps(value, ensure_ascii=False, indent=4, allow_nan=False)
    except ValueError:
        return "数字超过表示范围"
    if text != formatted:
        return "请使用四空格缩进的标准 JSON"
    for path in paths:
        item = value
        try:
            for key in path.split("."):
                item = item[int(key)] if isinstance(item, list) and key.isdecimal() else item[key]
            if not isinstance(item, str):
                return "内嵌 JSON 必须保留字符串类型"
            parse_json(item)
        except (KeyError, IndexError, TypeError, ValueError):
            return "内嵌 JSON 路径或内容无效"
    return None


class ApiDocument(HTMLParser):
    """读取模板约定的 pre > code，保留 HTML 实体解码后的文本。"""

    def __init__(self):
        super().__init__()
        self.ids = set()
        self.links = []
        self.examples = set()
        self.errors = []
        self.in_pre = False
        self.block = None

    def handle_starttag(self, tag, attrs):
        fields = dict(attrs)
        line = self.getpos()[0]
        if "id" in fields:
            anchor = fields["id"]
            if not anchor or anchor in self.ids:
                self.errors.append(f"第 {line} 行：空或重复的 id")
            self.ids.add(anchor)
        href = fields.get("href") or ""
        if href.startswith("#"):
            self.links.append((line, unquote(href[1:])))
        if self.block is not None:
            self.errors.append(f"第 {line} 行：示例内的 HTML 标签需要转义")
        if tag == "pre":
            self.in_pre = True
        if tag == "code" and self.in_pre:
            self.block = (line, fields, [])
        elif "data-example" in fields:
            self.errors.append(f"第 {line} 行：示例需放在 pre > code 中")

    def handle_data(self, data):
        if self.block is not None:
            self.block[2].append(data)
        elif self.in_pre and data.lstrip().startswith(("{", "[")):
            self.errors.append(f"第 {self.getpos()[0]} 行：JSON 需放在 code[data-example] 中")

    def handle_endtag(self, tag):
        if tag == "pre":
            self.in_pre = False
        if tag != "code" or self.block is None:
            return
        line, fields, parts = self.block
        self.block = None
        text = "".join(parts)
        if "data-example" not in fields:
            if text.lstrip().startswith(("{", "[")) or "data-json-string" in fields:
                self.errors.append(f"第 {line} 行：JSON 缺少 data-example 标识")
            return
        name = (fields.get("data-example") or "").strip()
        if not name or name in self.examples:
            self.errors.append(f"第 {line} 行：空或重复的示例标识")
        self.examples.add(name)
        error = check_sample(text, (fields.get("data-json-string") or "").split())
        if error:
            self.errors.append(f"第 {line} 行：{error}")

    def close(self):
        super().close()
        if self.block is not None or self.in_pre:
            self.errors.append("示例未闭合")
        for line, target in self.links:
            if target not in self.ids:
                self.errors.append(f"第 {line} 行：页内链接缺少目标")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    document = ApiDocument()
    args = parser.parse_args()
    document.feed(args.file.read_text(encoding="utf-8"))
    document.close()
    for message in document.errors:
        print(message)
    print(f"JSON 示例 {len(document.examples)} 个，页内链接 {len(document.links)} 个，"
          f"错误 {len(document.errors)} 个")
    return int(bool(document.errors))


if __name__ == "__main__":
    raise SystemExit(main())
