# Project Development Standard

一个通用 Agent Skill，统一承接开发流程和代码格式、命名、中文注释、日志、Java、文档及 Git 工作分支规范。先发现项目约束，再按任务读取对应参考文件，核查兼容性并报告真实验证结果；不包含特定业务协议、内部地址或凭据。

当前版本 `2.8.0` 增加按需读取的[日志规范](skills/project-development-standard/references/logging.md)。开发和评审可先看[团队日志速查](团队日志规范.md)，安装包离线可用。涉及[监控采集日志](skills/project-development-standard/references/logging.md#监控采集日志)时，由项目在 `AGENTS.md` 中链接平台规则和指标清单。

[纯 Git 操作](skills/project-development-standard/references/git-workflow.md#纯-git-操作)只要求合并和推送已有提交时，核对差异、门禁和远端结果，按风险复用验证证据或补做定向检查。开发、部署和验收各按授权执行。

普通开发按项目要求自检和回归。仅明确要求开发 CR 时启用[开发前后 HTML 对照](skills/project-development-standard/references/development-cr.md)，按流程确认影响、复核代码及交付离线分享版。

发布仓库：`eledd/project-development-standard`。可安装目录为 `skills/project-development-standard/`。

## 发布目录

```text
project-development-standard/
├── README.md
├── LICENSE
├── CHANGELOG.md
├── 团队日志规范.md
├── skills/
│   └── project-development-standard/
│       ├── SKILL.md
│       ├── LICENSE.txt
│       ├── agents/openai.yaml
│       ├── scripts/
│       │   └── check_branch_name.py
│       ├── assets/
│       │   └── templates/
│       │       ├── feature.md
│       │       ├── api.md
│       │       ├── design.md
│       │       └── review.md
│       └── references/
│           ├── change-workflows.md
│           ├── code-security.md
│           ├── coding-standard.md
│           ├── development-cr.md
│           ├── documentation.md
│           ├── git-workflow.md
│           ├── java-backend.md
│           ├── java-design-review.md
│           ├── java-rectification.md
│           ├── logging.md
│           ├── release.md
│           └── sensitive-chains.md
└── tests/
    └── test_skill_package.py
```

独立 Git 仓库应以本目录为根。安装对象是 `skills/project-development-standard/`，不是整个仓库；Skill 运行时只依赖该子目录内的文本，不需要业务项目、私有网络、特定 MCP、Python 包或其他 Skill。

## Skill 与项目规则的分工

- Skill：维护公共开发流程与基础标准；编码任务读取编码规范，涉及 Java 时追加 Java 规范，文档任务读取文档规范，创建或选择工作分支时读取 Git 分支规范，敏感链路按需检查。不必为每份参考文件创建独立 Skill。
- 项目规则：只补充技术栈、工具配置、明确的格式差异、业务协议、目录模板、构建限制和检查命令，不必复制本包的公共规范。
- 团队强制执行：由项目钩子、CI 与代码评审承接，安装 Skill 本身不创建这些设施。

项目没有专用规范时使用本包基础标准，保持存量风格；已有明确格式配置时沿用，避免无关迁移。授权、安全、兼容性和业务语义冲突先确认，不能简单按“项目优先”放宽限制。没有取得团队专用规则时报告缺口，不把本包宣称为团队全部标准。

## 项目最小接入

同事安装一次同版本 Skill，可用于多个项目；每个项目只需在已有 `AGENTS.md` 中声明适用范围与项目差异。例如：

```markdown
## 开发规范

进行本项目的开发、修复、重构、评审、Git 交付或文档维护时，使用
`project-development-standard`，按任务读取其公共规范。
仅讨论或评审时不自动改代码；缺失或版本不符时明确说明。

本项目的技术栈、业务边界、检查命令和额外限制见本文件后续约定。
```

上例需要按实际安装版本和项目要求完善，不会自动写入其他仓库。项目引用的业务规则仍必须对同事可访问，不能依赖维护者个人目录；本包不能代替未提供的内部协议或团队标准。

## 安装与使用

### Codex

自动选择基于任务语义与 Skill 描述，不是固定关键词匹配；需要先安装并被当前工具发现。包中已允许隐式调用，但不能保证每次自动选中，也不能替代项目规则或 CI 约束。

可用下面的示例做实际触发验证：

- 应选择：结合当前项目梳理需求并设计技术方案，先不要改代码。
- 应选择：按项目规范实现这个需求，补充回归验证。
- 应选择：检查本次 Java 改动的格式、中文注释和异常日志，不做无关重构。
- 应选择：整理当前功能文档，统一命名并核对代码，不自动删除历史记录。
- 应选择：核查前后端联调契约，整理本次发布前的检查项。
- 应选择：评审现有方案的兼容性风险，仅给出意见。
- 应选择：按项目约定给本次缺陷修复命名并创建 Git 工作分支，先确认基线和同名分支。
- “把已测的开发分支合入 pre 并推送”应核验来源提交、合并差异和远端目标。没有新增风险且证据适用时，到推送核验为止。
- “合并有冲突，按新接口解决”应核查冲突取舍和受影响的调用方，在最终结果上复验相关场景。仅有编译成功记录不能证明接口行为正确。
- 不应仅因关键词选择：解释什么是需求分析，或介绍通用架构概念。
- 不应选择：撰写与代码项目无关的营销文案。

这些是人工评估示例，不代表已经执行了自动触发评估；不同工具和模型需在实际安装后分别验证。

可以在 Codex 中明确请求：

```text
使用 $skill-installer，从 GitHub 仓库 eledd/project-development-standard
安装 skills/project-development-standard。团队使用时固定到确认过的提交版本。
```

Skill 目录链接：

```text
https://github.com/eledd/project-development-standard/tree/main/skills/project-development-standard
```

如果使用已安装的官方安装器，可执行下面的命令形式。脚本路径以本机实际安装位置为准；首次试用可读取 main，团队推广时将 main 替换为确认过的提交 SHA：

```bash
python3 "<skill-installer目录>/scripts/install-skill-from-github.py" \
  --repo "eledd/project-development-standard" \
  --path "skills/project-development-standard" \
  --ref "main"
```

安装器默认写入 Codex 用户级 skills 目录；已有同名目录时会拒绝覆盖，需要先核查来源及升级方式，不直接删除或覆盖。安装成功后的后续对话可显式调用：

```text
$project-development-standard
读取适用的公共规范和当前项目差异，再完成本次任务并报告实际验证结果。
```

### 私有 Git 与仓库级接入

官方 GitHub 安装器的 `--repo` 针对 GitHub，不适用于任意内部 Git 域名。内部 Git 可通过已有受控流程拉取固定版本，再将完整 Skill 子目录放入工具支持的 skills 位置；不要只复制 `SKILL.md` 而漏掉参考文件。拉取与安装需要使用者的实际权限。

使用仓库级方式时，可将该 Skill 目录作为固定版本副本放入项目支持的位置。项目 `AGENTS.md` 引用该入口，并说明本项目规范在哪里；不要在通用 Skill 内添加项目专用规则。同名的全局安装与仓库副本并存时，应确认当前工具实际发现的版本；项目需要固定版本时，明确读取对应仓库副本。

其他 Agent 按其支持的 Skill 格式与规则入口配置，不承诺一次安装覆盖所有工具。即使不支持自动发现，也可以让 Agent 直接读取安装后的 `SKILL.md` 及其中需要的参考文件。

## 版本维护

版本以 Skill frontmatter 的 `metadata.version` 为准。各版本变更见 [CHANGELOG](CHANGELOG.md)。实际发布状态以远端提交为准。消费者固定已核实的标签或提交，升级时检查变更并重新验证项目接入。新功能开始前仍需获取业务仓库最新主干。

公共流程与规范只在本仓库维护。项目内的 Skill 是发布版本副本，项目专用约定留在该项目中；不要同时修改多个副本作为不同维护源。更新维护源不代表用户级安装、各项目副本和同事机器已同步。

本仓库按 [LICENSE](LICENSE) 授权（默认 MIT，发布前由所有者确认是否调整持有人与许可证类型）。公开发布前仍需核实版权、脱敏与所在组织的发布要求；Git 初始化、提交、推送和全局安装分别按实际授权执行，不因目录已经整理就视为已经发布或安装。

## 本地验证

发布前运行不联网的包验证：

```bash
python3 -B -m unittest discover -s tests -p test_skill_package.py
```

测试在临时安装目录中验证版本一致性、参考文件、章节链接和路径边界，不改用户级安装。发布前另需检查内部信息、凭据和实际任务的执行行为。

## 文档规范的参考资料

文档分类参考 [Diátaxis](https://diataxis.fr/) 和[渐进式采用建议](https://diataxis.fr/how-to-use-diataxis/)。目录和写作参考 [GitLab 目录与引用规范](https://docs.gitlab.com/development/documentation/site_architecture/folder_structure/)、[Docs as Code](https://www.writethedocs.org/guide/docs-as-code/) 和 [Google 开发文档写作指南](https://developers.google.com/style)。安装包可离线使用。
