---
name: pi
description: "Use when you need a minimal, extensible terminal AI coding agent harness in TypeScript — npm @earendil-works/pi-coding-agent 1.12.0, extensions/skills/prompt templates, multi-provider (OpenAI/Anthropic/Google) routing, container isolation (Docker/Gondolin/OpenShell); also for `pi: command not found`, Node 22.19.0 or newer engine errors, and EACCES on a global install. Pi: minimalist terminal coding agent."
license: MIT
metadata:
  category: ai
  tags: "ai, agent, coding-agent, terminal, llm, typescript, extension, pi"
---

> **项目地址：** <https://github.com/earendil-works/pi>
>
> **官网 / 文档：** <https://pi.dev> ｜ <https://pi.dev/docs/latest>
>
> **最新版本：** 1.12.0（截至 2026-12，npm `@earendil-works/pi-coding-agent` latest 实测，2026-12-25 发布；另有 `legacy-node20` 0.74.2 通道）
>
> **许可证：** MIT

> **v1.5–v1.12 变化（可选读）**：v1.12.0 修复版本范围解析的 ReDoS（semver 7.8.6）与 bash 工具超时提示；v1.5.1 新增 `pi auth login|logout <provider>`（不启动会话即可登录/登出）、空闲提示缓存保温（最长 30 分钟）、Anthropic 消息线程化、更丰富的 Mermaid 图，以及 `pi update --extensions` 逐包报告更新结果；1.5.2 支持会话原目录已删除时 `Fork` 到当前目录（启动、`/resume`、`/import`、`ctx.switchSession()` 都适用），并修复 `/import` 残留副本。注意 1.5.1 的兼容性变化：Grep 工具的 `GrepOperations.readFile` 不再为上下文行回调；OpenAI 兼容模型在禁用全部工具时不再发送空 `"tools": []`（修 vLLM 0.20+ 的 400 错误）。

## 概述

Pi 是一个面向工程化场景的 **Agent Harness**，不仅是单一 CLI。

- `@earendil-works/pi-coding-agent`：交互式终端编码 Agent
- `@earendil-works/pi-agent-core`：Agent 运行时（工具调用 + 状态管理）
- `@earendil-works/pi-ai`：统一多模型 Provider API
- `@earendil-works/pi-tui`：终端 UI 渲染库

适用场景：

- 终端内多步代码任务（读改代码、执行命令、追踪上下文）
- 自建可扩展 Agent（Extensions / Skills / Prompt Templates）
- 需要模型供应商可替换、可审计、可容器化的团队环境

---

## 环境与安装

### 前置要求

- Node.js `>=22.19.0`
- npm（或等价 Node 包管理器）

### 常用安装方式

```bash
# 全局安装 coding agent CLI
npm install -g @earendil-works/pi-coding-agent

# 验证版本
pi --version
```

如需源码开发：

```bash
git clone https://github.com/earendil-works/pi.git
cd pi
npm install --ignore-scripts
npm run build
```

> 上游仓库是 monorepo，官方开发流程以 `npm install --ignore-scripts`、`npm run build`、`npm run check` 为主。

---

## 核心能力速览

| 能力 | 说明 |
|------|------|
| 多模型统一接入 | OpenAI / Anthropic / Google 等 Provider 统一抽象 |
| Agent 运行时 | 工具调用、会话状态、任务分解与执行 |
| CLI + TUI | 终端交互式编码体验，适配日常研发流程 |
| 可扩展机制 | Extensions、Skills、Prompt 模板、主题 |
| 容器化方案 | Gondolin / Docker / OpenShell 等隔离模式 |
| 工程化发布 | Monorepo + release 流程 + 依赖锁定策略 |

---

## 命令参考

> Pi 是最小化的 Agent Harness，CLI 主要用于验证安装。以下为基本探测命令：

```bash
pi --help
pi --version
pi auth login <provider>     # 1.5.1+：只登录，不启动会话（支持 API Key / 无浏览器登录）
pi auth logout <provider>
pi update                    # 自更新 Pi
pi update --extensions       # 逐包报告扩展更新（npm 版本或 git commit 变化）
```

开发仓库常用校验命令（在 `pi` 源码目录）：

```bash
npm run build
npm run check
npm run test
```

---

## 典型工作流

### 1) 本地终端编码助手

1. 在项目目录启动 `pi`
2. 让 Agent 分析需求并分步执行
3. 审阅改动与命令输出
4. 人工确认后提交

### 2) 团队扩展能力

1. 基于 Extensions 定义团队工具接入方式
2. 把可复用提示流程沉淀为 Skills
3. 在仓库内版本化管理配置，确保团队一致性

### 3) 强隔离执行

1. 对高权限任务采用容器/沙箱模式
2. 将内置工具与 `!` 命令路由到隔离环境
3. 保留宿主机 Provider 凭据与审计链路

---

## 安全与最佳实践

Pi 默认继承启动进程权限，不自带强制权限沙箱。生产建议：

- 对不受信任的任务启用容器化（Docker / Gondolin / OpenShell）
- 将敏感凭据放在最小权限环境变量中
- 固定依赖版本并审查 lockfile 变更
- 在 CI 中执行 `npm ci --ignore-scripts` + 安全审计

---

## 常见问题（FAQ）

| 问题 | 解决建议 |
|------|---------|
| `pi` 命令不可用 | 检查 Node 版本与全局安装路径，重新安装 `@earendil-works/pi-coding-agent` |
| 依赖安装失败 | 使用官方推荐的 `npm install --ignore-scripts`，并检查网络代理 |
| 模型调用异常 | 核对 Provider API Key、Base URL 与模型名称配置 |
| 想限制工具权限 | 使用容器化/沙箱运行，不要直接在高权限宿主机执行不受信任的任务 |
| 团队想统一规范 | 将 Skills/模板/配置文件纳入仓库版本控制并走 PR 审查 |
| 安装报 `EBADENGINE` / `Unsupported engine` | Node 版本低于 22.19.0：升级 Node，或改用 `legacy-node20` 通道的 0.74.2 |
| 全局安装报 `EACCES` | 不要用 `sudo npm i -g`：改 `npm config set prefix ~/.npm-global` 后重装，或改用 nvm/npx |
| `npm install` 在源码里跑构建脚本失败 | monorepo 用官方流程：`npm install --ignore-scripts && npm run build` |
| 会话目录被移动/删除后无法继续 | 1.5.2 起在启动、`/resume`、`/import` 时可选 `Fork`，把会话复制到当前目录作为新会话（新 ID），之后不再追问 |
| 直连 vLLM/LiteLLM 的模型报 `tools must not be an empty array` | 1.5.1 起 OpenAI 兼容模型禁用全部工具时不再发 `"tools": []`；若代理仍要求带工具历史，在 models.json 里设 `compat.requiresToolsWithToolHistory: true` |
| `pi update --extensions` 显示无更新但我预期有 | 输出会区分 unchanged / skipped / warned；离线模式打印 `Skipped package updates (offline mode)`；有告警但无变更时看告警内容而非版本号 |

---

## AI 使用建议

- 用户提到「Pi」「Agent Harness」「终端编码代理」「多 Provider 统一接入」时优先加载本技能。
- 回答部署问题时先确认是 **个人本地使用** 还是 **团队隔离部署**。
- 涉及权限控制时明确说明：Pi 默认不提供强制沙箱，应结合容器方案。
- 涉及版本差异时提醒以 `pi --version` 与 Releases 页面为准。

---

## 相关技能

- **opencode** — 同类终端编码 Agent，可对比其配置体系与权限模型：[../opencode/SKILL.md](../opencode/SKILL.md)
- **hermes-agent** — 带自学习闭环的终端 Agent：[../hermes-agent/SKILL.md](../hermes-agent/SKILL.md)
- **superpowers-zh** — 与具体客户端正交的方法论层（澄清→计划→TDD→验证）：[../superpowers-zh/SKILL.md](../superpowers-zh/SKILL.md)

---

## 参考资源

- 项目主页：<https://pi.dev>
- 文档：<https://pi.dev/docs/latest>
- Releases：<https://github.com/earendil-works/pi/releases>
- npm 包：<https://www.npmjs.com/package/@earendil-works/pi-coding-agent>
- 官方 CLI 工具集（以「CLI + README」渐进式披露替代 MCP 的方案）：<https://github.com/badlogic/agent-tools>
- 上游中文教程：<https://znlgis.github.io/ai/pi/>
