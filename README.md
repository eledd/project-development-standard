# Project Development Standard

一个通用 Agent Skill，统一承接开发流程和代码格式、命名、中文注释、日志、Java、文档及 Git 工作分支规范。先发现项目约束，再按任务读取对应参考文件，核查兼容性并报告真实验证结果；不包含特定业务协议、内部地址或凭据。

当前版本 `3.2.0` 先读入口和[团队强制要求](skills/project-development-standard/team/team-policy.md)，再按任务、风险选章。HTTP 接口从方案到验收遵循[接口路径与契约](skills/project-development-standard/references/coding-standard.md#http-接口路径与契约)。开发和评审可先看[团队日志速查](团队日志规范.md)。涉及[监控采集日志](skills/project-development-standard/references/logging.md#监控采集日志)时，平台规则团队共享，项目只维护自己的指标清单。

新建独立接口文档默认使用[离线 HTML 模板](skills/project-development-standard/assets/templates/api.html)，按角色和场景组织可复制的请求与响应。格式例外及校验命令见[接口文档交付](skills/project-development-standard/references/documentation.md#接口文档交付)。

安装 Skill 不会启用 Git Hook 或 CI。自动检查见[项目接入示例](#git-hook-与-ci)，触发与执行效果见[场景验收](evals/scenarios.md)。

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
├── evals/scenarios.md
├── skills/
│   └── project-development-standard/
│       ├── SKILL.md
│       ├── LICENSE.txt
│       ├── agents/openai.yaml
│       ├── team/team-policy.md
│       ├── scripts/
│       │   ├── check_api_html.py
│       │   ├── check_branch_name.py
│       │   └── check_changes.py
│       ├── assets/
│       │   └── templates/
│       │       ├── feature.md
│       │       ├── api.html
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
│           ├── logging-examples.md
│           ├── release.md
│           └── sensitive-chains.md
└── tests/
    ├── test_checks.py
    ├── test_rule_integrity.py
    └── test_skill_package.py
```

独立 Git 仓库应以本目录为根。安装对象是 `skills/project-development-standard/`，不是整个仓库；Skill 运行时只依赖该子目录内的文本，不需要业务项目、私有网络、特定 MCP、Python 包或其他 Skill。

## Skill 与项目规则的分工

- 公共流程：入口按任务选择规范，详细要求只在所属章节维护。
- 团队规则：随包提供强制项和例外处理。内部发行方固定公共包提交，在私有分发目录补充团队平台规则，由内部版 `team/team-policy.md` 明确引用；校验后整体分发一个包，不把内部资料写回公开仓库，不依赖同名 Skill 自动合并。
- 项目规则：只补充技术栈、服务差异、已批准的例外、业务契约、构建限制和检查命令。不要复制团队规范或引用个人绝对路径。

团队强制项不因工具默认值而降级。未规定的细节沿用项目配置；不能同时满足且没有已批准例外时，说明冲突，暂停受影响步骤。缺少内部细则时标明未核实范围。

## 项目最小接入

同事安装一次同版本 Skill，可用于多个项目；每个项目只需在已有 `AGENTS.md` 中声明适用范围与项目差异。例如：

```markdown
## 开发规范

进行本项目的开发、修复、重构、评审、Git 交付或文档维护时，使用
`project-development-standard` 团队版，按任务读取团队规范和本项目例外。
仅讨论或评审时不自动改代码；缺失或版本不符时明确说明。

本项目的技术栈、业务边界、检查命令和额外限制见本文件后续约定。
```

上例需要按实际安装版本和项目要求完善，不会自动写入其他仓库。项目引用的业务规则仍必须对同事可访问，不能依赖维护者个人目录；本包不能代替未提供的内部协议或团队标准。

## Git Hook 与 CI

两端使用同一固定版本的 `scripts/` 目录（Python 3.8+ 和 Git）。示例中的 `CHECK_DIR` 代表已核实的脚本目录，由接入方提供，不假定 CI 已安装个人 Skill。优先复用项目已有检查，不重复运行同类规则。以下均为示例，不会自动安装。

**本地提交**：先用 `git rev-parse --git-path hooks/pre-commit` 查实际路径，核对可执行位、现有脚本及其退出码。在一个克隆中经授权接入一次，之后普通提交自动触发；其他同事另行接入。下面只是默认告警片段，不要覆盖已有钩子或吞掉其他检查的失败：

```sh
if [ -n "${CHECK_DIR:-}" ] && [ -f "$CHECK_DIR/check_changes.py" ]; then
    python3 -B "$CHECK_DIR/check_changes.py" --staged ||
        printf '%s\n' '团队检查未完成，请核对 Python 和脚本' >&2
else
    printf '%s\n' '团队检查未接入或脚本缺失' >&2
fi
```

**内部构建平台**：在开发分支推送或合并请求事件中增加独立步骤。由平台提供开发源分支短名、比较基线和候选提交的完整 SHA；合并请求可用目标与源的共同祖先作为基线。检查最终合并结果时改用原目标和合并候选，仍传开发源分支。浅克隆须确保两个提交对象都在，不能用分离 HEAD 或目标分支名冒充源分支。CI 从可信的固定版本读取脚本和策略，不运行待审代码提供的门禁脚本。

```sh
python3 -B "${CHECK_DIR:?}/check_changes.py" \
  --ci "${BASE_SHA:?}" "${HEAD_SHA:?}" --branch "${SOURCE_BRANCH:?}" --strict
```

- 试运行先移除 `--strict`，并把步骤设为非阻断。默认违规或未完成会打印提示，参数错误或脚本无法启动仍可能非零退出。严格模式：0 通过、1 违规、2 检查未完成或参数错误。要禁止合并，还须平台将该步骤设为必需且失败不可忽略，并验证对应提交的检查状态。
- 长期分支名称合法不表示可直接开发。额外保护分支用 `--protected 名称`，已确认的旧分支用 `--legacy 名称` 豁免命名，两者均可重复，保护优先。旧分支仍检查差异。自定义命名用项目检查器，不把所有分支列为豁免。仅凭分支名不能判定是否已授权合并。
- 检查器只看分支和增量空白错误、冲突标记。文档、格式、测试等另接项目已有命令，区分实际执行与跳过；不在本地钩子自动构建。业务语义、注释准确性、兼容性和日志采集效果仍需评审和验证。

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
python3 -B -m unittest discover -s tests
```

测试在临时安装目录中验证版本、引用、路径边界，并通过临时 Git 索引及只读提交比较核查脚本行为，不改用户级安装。发布前另查内部信息、凭据，按[场景验收](evals/scenarios.md)验证 Agent 行为。

### 规则完整性

只优化读取方式：同一上下文复用仍适用的证据，按任务选择完整章节，需要时再看示例。代码任务和代码评审不得省略基础规范，跨领域同时追加命中的专项。范围不确定时读全相关规范。检查不设置 Token 上限，不需要分词器。

```bash
python3 -B -m unittest discover -s tests -p test_rule_integrity.py
```

以 3.0.0 为规则基线，检查关键入口、Java 规则编号与等级、关键条款和模拟删改。规则变更先确认业务含义、适用范围和审批，再同步测试；不要只为通过而更新预期。静态检查不能证明语义等价或模型执行效果，仍需[场景验收](evals/scenarios.md)。

## 文档规范的参考资料

文档分类参考 [Diátaxis](https://diataxis.fr/) 和[渐进式采用建议](https://diataxis.fr/how-to-use-diataxis/)。目录和写作参考 [GitLab 目录与引用规范](https://docs.gitlab.com/development/documentation/site_architecture/folder_structure/)、[Docs as Code](https://www.writethedocs.org/guide/docs-as-code/) 和 [Google 开发文档写作指南](https://developers.google.com/style)。安装包可离线使用。
