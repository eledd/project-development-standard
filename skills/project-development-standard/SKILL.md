---
name: project-development-standard
description: 已有项目的需求方案、开发、修复、重构、测试、评审、Git 分支管理、合并、推送、交付和项目文档维护。含 Java 规范检查、分级整改与设计审查。代码解释和通用问答无需启动。
metadata:
  version: "2.7.0"
---

# 项目开发流程

## 先定范围

- 简单查询直接查证。仅讨论、排查、评审或拟方案时按请求交付，不自动写文件、切分支或实施。实施前核实仓库、适用的 `AGENTS.md`、固定版、技术栈、分支、工作区与暂存区、验证限制，保护已有改动。缺规则时说明缺口并查实现与调用方。关键安全、兼容或授权冲突先确认，继续不受影响的部分。
- 仅查询、切换、同步分支或合并、推送已有提交时，先按[纯 Git 操作](references/git-workflow.md#纯-git-操作)判断检查范围。不要因差异中含有源码就启动开发流程。
- 普通开发只走本流程。仅明确要求等价重构、疑难诊断、测试先行、领域建模或方案拷问时，分别按需补用可用的 `safe-refactor`、`diagnosing-bugs`、`tdd`、`domain-modeling`、`grilling`。缺少专项工具时沿用项目允许的等效方法并说明限制。共用范围、证据和验证，不递归启动。

## 按任务选读

只读当前动作和风险命中的章节，交叉引用按条件补读，未变化的内容不重读。项目替代规则须核实适用范围，不放宽授权、兼容与回归要求。

- **方案**。按[需求与方案](references/change-workflows.md#需求与方案任务)区分现状、建议和待确认项。
- **开发、修复、重构、测试**。按[代码任务](references/change-workflows.md#代码任务)和[编码规范](references/coding-standard.md)实施、验证。只读代码评审按同一标准核查差异、影响和测试缺口，跳过实施步骤。
- **Java**。代码任务与评审按[后端规范](references/java-backend.md)适用章节自检，区分生产和测试。明确要求规范检查、整改或规范化才读[分级整改](references/java-rectification.md)，检查只报告。单独检查设计读[设计审查](references/java-design-review.md)，已覆盖的检查不重复。
- **文档**。维护或评审时读[文档任务](references/change-workflows.md#文档任务)，按操作选读[文档规范](references/documentation.md)。仅查阅资料不启动维护流程。
- **新建或复用开发分支**。独立开发首次编辑前及续做按[创建与复用](references/git-workflow.md#创建与复用)判定归属。涉及环境分支时按[提测与上线](references/git-workflow.md#提测与上线)核对对应阶段。
- **高影响变更**。身份、权限、会话、凭据、回调、持久化、删除及对外行为按[链路检查](references/sensitive-chains.md)及适用的认证、SQL 细则执行。共享配置、跨端协议、缓存、并发和异步链路查到最终消费方，核对失败、降级与回滚。
- **代码安全**。无关跳过，按[通则及命中项](references/code-security.md)自检。S1 输入/SQL、S2 认证授权/批量、S3 出站、S4 解析、S5 凭据、S6 依赖、S7 敏感数据、S8 错误/重试/降级、S9 文件/跨域、S10 模型/Agent/RAG。仅全面安全审查通读。
- **跨服务、联调与发布**。跨服务按[服务影响](references/release.md#服务影响与发布范围)核对改动与部署范围，单服务小改简述即可。联调或发布另查[验收与发布准备](references/release.md#联调验收与发布准备)。
- **手动 CR**。仅明确要求本任务「做 CR」、生成开发 CR 或指定开发前后 HTML 报告时，按[开发 CR](references/development-cr.md)执行确认与复核。单独点名 `$code-review` 只做独立审查。其余任务不生成开发 CR、不等待 CR 确认。

## 交付

按实际差异说明结果、适用规范与例外、兼容性、验证及缺口。区分工作区、暂存快照、CI、提交、推送、部署和环境验收。技能本身不授权安装依赖、改钩子、删除、暂存、提交、推送、迁移、部署或生产操作。
