#!/usr/bin/env python3
"""只读检查开发分支及增量空白问题。默认告警，严格模式返回检查结果。"""

import argparse
import re
import subprocess
import sys

from check_branch_name import LONG_LIVED_BRANCHES, check


def git(*args, capture=True):
    """只取检查结果，避免把变更行或 Git 错误中的敏感内容写进 CI 日志。"""
    return subprocess.run(["git", *args], stdout=subprocess.PIPE if capture else subprocess.DEVNULL,
                          stderr=subprocess.DEVNULL, timeout=15)


def inspect_changes(args):
    if args.staged:
        current = git("symbolic-ref", "--quiet", "--short", "HEAD")
        if current.returncode:
            raise ValueError("无法确定本地分支，请核对仓库与分离 HEAD 状态")
        branch = current.stdout.decode("utf-8").strip()
        comparison = ["--cached"]
    else:
        branch = args.branch
        comparison = args.ci
        for sha in comparison:
            if not re.fullmatch(r"[0-9a-fA-F]{40}|[0-9a-fA-F]{64}", sha):
                raise ValueError("CI 需要两个完整提交 SHA")
            if git("cat-file", "-t", sha).stdout.strip() != b"commit":
                raise ValueError("缺少基线或候选提交，请检查浅克隆和实际检出版本")

    if (not branch or branch.startswith(("-", "refs/"))
            or git("check-ref-format", "refs/heads/" + branch).returncode):
        raise ValueError("需要有效的源分支短名")
    if branch in LONG_LIVED_BRANCHES or branch in args.protected:
        errors = ["当前为长期或受保护分支，不直接开发；正式合并另核对授权与来源"]
    elif branch in args.legacy:
        print("[跳过] 经确认的存量分支不追溯命名，仍检查差异")
        errors = []
    else:
        _, errors, notes = check(branch)
        for note in notes:
            print("[建议]", note)

    # --check 只看本次引入的空白错误和冲突标记，不读取未暂存正文做检查。
    diff = git("diff", "--no-ext-diff", "--no-textconv", "--check", *comparison, "--", capture=False)
    if diff.returncode == 2:
        errors.append("差异含空白问题或冲突标记，请在本地对相同范围执行 git diff --check")
    elif diff.returncode:
        raise ValueError("无法检查 Git 差异，请核对仓库和比较范围")
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--staged", action="store_true", help="检查当前分支和暂存区")
    mode.add_argument("--ci", nargs=2, metavar=("BASE", "HEAD"), help="比较两个已核实的提交")
    parser.add_argument("--branch", help="CI 中实际开发源分支短名，不使用目标分支")
    parser.add_argument("--protected", action="append", default=[], help="额外受保护分支，可重复")
    parser.add_argument("--legacy", action="append", default=[], help="已确认的存量分支全名，可重复")
    parser.add_argument("--strict", action="store_true", help="不合规返回 1，未完成返回 2")
    args = parser.parse_args()
    if args.staged and args.branch is not None:
        parser.error("本地模式只读取当前分支")
    try:
        errors = inspect_changes(args)
    except (OSError, subprocess.TimeoutExpired, ValueError) as error:
        reason = str(error) if type(error) is ValueError else "Git 执行失败或超时"
        print("[未完成]", reason, file=sys.stderr)
        return 2 if args.strict else 0
    for message in errors:
        print("[失败]" if args.strict else "[告警]", message, file=sys.stderr)
    if not errors:
        print("[完成] 分支与增量差异检查未发现违规")
    return 1 if errors and args.strict else 0


if __name__ == "__main__":
    sys.exit(main())
