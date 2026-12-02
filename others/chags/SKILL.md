---
name: chags
description: "Use when building or extending CHAGS (Chinese Historical Anecdotes Game Series): each Chinese historical anecdote is one small kids game built with Phaser 4.2 inside a Vue 3.5 + Pinia shell (TypeScript 5.9.3, Vite 8, pnpm workspace, zh/en bilingual). Covers the GameModule/GameContext contract, gameplay template library, JSON + zod content model, IndexedDB saves with spaced-review scheduling, Vitest/Playwright quality gates, and Tauri/Capacitor packaging."
license: MIT
metadata:
  category: others
  tags: "vue, typescript, phaser, game, education, i18n, vite, pnpm"
---

> **项目地址：** <https://github.com/znlgis/CHAGS>
>
> **在线试玩：** <https://znlgis.github.io/chags/>
>
> **官方文档：** <https://znlgis.github.io/others/CHAGS/>
>
> **包管理器：** pnpm 11.22.0（`packageManager` 字段锁版本）+ Node.js 24
>
> **版本：** `v0.1.3`（2026-10-28，[GitHub Releases](https://github.com/znlgis/CHAGS/releases)；仓库根 `package.json` 的 version 为 0.1.0，截至 2026-11 仍为最新正式 tag）
>
> **许可证：** MIT

## 概述

CHAGS（Chinese Historical Anecdotes Game Series，中国历史典故儿童游戏合集）是面向 6–12 岁儿童的开源 H5 游戏合集：「一个典故一个小游戏」，让孩子在「做」故事的过程中记住典故。当前共 **53 条内容、分两组**：典故组 17 条（神话 / 传说 / 信史 / 寓言）+ 三十六计组 36 条，每条一个专属动词。界面 / 内容 / 语音支持中英双语一键切换。架构是「Phaser 4.2 管游戏 + Vue 3.5 管外壳」的双栈：外壳负责典故馆 / 图鉴 / 路由，每个典故是一个独立游戏包，懒加载、纯代码绘制。无后端、无账号、无广告，进度只存本机 IndexedDB；同一份站点产物还能打成 Windows 便携 exe（约 3.3 MB）与安卓 apk。

### 核心特性

| 特性 | 说明 |
|------|------|
| 内容合集 | 53 条 = 典故 17 部（神话 / 传说 / 信史 / 寓言）+ 三十六计 36 计；每条一个只属于它的「动词」 |
| 分组 | `packages/content/src/groups.ts` 的 `GROUPS`：`allusion`（按 `yearApprox` 排）与 `stratagem`（按计策序号排），新增分组只改这张表 |
| 双栈隔离 | Phaser 绝不进外壳首屏包，只在进入游戏时按需加载 |
| 契约层 | `packages/game-kit` 定义 GameModule / GameContext / 事件协议，游戏与外壳互不认识 |
| 玩法模板库 | 26 个模板 id（`packages/content/src/schema.ts` 的 `TEMPLATE_IDS`）：典故组 substitution / tap / place / aim / sort / trace / wait / beacon / mark / split / burrow / butcher（12 个）；三十六计组 ruse / siege / borrow / stillness / window / show / twoline / read / matchup / probe / lure / chase / swap / chain（14 个） |
| 内容驱动 | 典故 = 一份 JSON（zod schema 构建期校验），换典故不改代码 |
| 记忆工程 | `keyMoment` 关键抉择 + `misconceptions` + transfer 迁移题 + 1/3/7/21/60 天复习调度 |
| 质量门禁 | `pnpm verify` 六连跑 + Playwright 真实鼠标操作通关 + 体积守卫 |
| 多端分发 | Web 静态站点 / Tauri 2 便携 exe / Capacitor 8 apk |

---

## 环境准备 / 快速开始

### 前置条件

- Node.js 24.x（Vite 8 要求现代 Node，CI 统一用 Node 24）
- pnpm 11.x（根 `package.json` 声明 `"packageManager": "pnpm@11.22.0"`）
- Chromium 系浏览器（开发预览与端到端测试）

### 安装与启动

```bash
git clone https://github.com/znlgis/CHAGS.git
cd CHAGS
pnpm install
pnpm dev        # http://127.0.0.1:5183（strictPort，端口被占用会直接报错）
```

### 验证方式

```bash
pnpm verify     # typecheck → lint → test → content:check → build → size，全绿才算「完成」
pnpm e2e        # 首次需 npx playwright install chromium
```

### 常用命令

| 命令 | 作用 |
|------|------|
| `pnpm dev` | 开发服务器 `127.0.0.1:5183`（改 packages/games 即时热更新） |
| `pnpm verify` | 提交前完整门禁：typecheck → lint → test → content:check → build → size |
| `pnpm test` | Vitest 单测（Node 环境，纯逻辑，不碰 DOM / WebGL） |
| `pnpm content:check` | 典故 JSON + 模板关卡脚本 + 双语完整性校验 |
| `pnpm e2e` / `pnpm e2e:dist` | Playwright 端到端（开发服务器 / 生产构建产物） |
| `pnpm audit:i18n` | 双语版面巡检，截图到 `.scratch/i18n-audit/`（不入库） |
| `pnpm dist:win` / `pnpm dist:apk` | 打包 Windows 便携 exe / 安卓 apk |

### 调试直达

```text
http://127.0.0.1:5183/?autoplay=1#/play/caochong-elephant   # 自动通关，用于无头验证
http://127.0.0.1:5183/?lang=en#/play/pangu                  # 强制英文（界面 + 内容 + 语音）
http://127.0.0.1:5183/?seed=fixed#/play/pangu               # 注入确定性种子（预留参数）
```

事件轨迹观测：控制台里 `window.__chags.events`（事件序列）与 `window.__chags.lastError`（最近一次载入失败详情）。

---

## 工程结构

```text
CHAGS/
├─ apps/
│  ├─ site/          # Vue 3.5 外壳：典故馆 / 我的图鉴 / 游戏宿主（唯一产品代码入口）
│  ├─ desktop/       # Tauri 2 桌面壳（Windows 便携 exe）
│  └─ mobile/        # Capacitor 8 安卓壳（apk）
├─ packages/
│  ├─ game-kit/      # 契约层：GameManifest / GameContext / GameModule / 事件 / 平台接口（不含 Phaser）
│  ├─ content/       # 17 份典故 JSON + zod schema + 英文翻译补丁
│  ├─ templates/     # 玩法模板库 + defineGame + 关卡脚本 schema + content:check CLI
│  ├─ phaser-kit/    # Phaser 启动器 / 主题 / BaseScene / 卡通绘制 / 拖拽控制器
│  ├─ platform/      # Web 平台实现：IndexedDB / WebAudio / TTS / 生命周期
│  ├─ progress/      # 存档 + 复习调度（纯 TS，可单测）
│  └─ i18n/          # 界面文案表与取词器
├─ games/<id>/src/   # 53 个游戏包：manifest / logic / art / index (+ 专属 scenes/)
├─ e2e/              # Playwright：冒烟 / 真实操作 / 双语 / 慢设备 / 截图
├─ scripts/          # 体积守卫 / apk 构建 / 图标生成
└─ docs/             # 技术方案、典故方案、打包方案
```

五层分工：**外壳**（apps/site，路由 + Pinia + 宿主）→ **游戏包**（games/*，场景编排 + 绘制 + 纯逻辑）→ **契约**（game-kit）→ **模板 / 渲染工具箱**（templates + phaser-kit）→ **平台 / 进度 / 文案**（platform + progress + i18n）。

依赖方向永远向下，且 `game-kit` 与 `content` 不含 Phaser 依赖（外壳可以安全 import）；所有包都是 private 包，`exports` 直连源码、无构建步骤，改一处全仓即时生效。

---

## 核心契约与机制

完整内容见 [reference/api-reference.md](reference/api-reference.md)。

## 典型工作流：从零新增一个典故

以「孔融让梨」（复用 `place` 模板）为例的端到端流程。

**输入**：定性（信史 · 东汉 · `yearApprox: 190`）、一句话寓意、真实出处原文、玩法骨架（三只大小不同的梨送到三位家人手里）。

**步骤 1：写内容 JSON（内容先立住）**

新建 `packages/content/src/entries/kongrong.json`，再在 `entries/index.ts` 注册两行：

```typescript
import rawKongrong from './kongrong.json';
// 在 entries 数组里追加：
EntrySummarySchema.parse(rawKongrong),
```

**步骤 2：写英文补丁**

新建 `i18n/en/kongrong.json`（结构镜像），在 `i18n/index.ts` 的 `patches.en` 注册。注意 `orbs[].speak` 这类面向孩子的关卡文案也要翻译，漏翻会被 CJK 扫描抓住。

**步骤 3：跑内容校验**

```bash
pnpm content:check
# · 孔融让梨 (kongrong)
#   · 信史 / 2 幕故事 / 3 道复习题 / 1 段玩法：place
```

脚本非法（光球数与槽位数不一致、凑不出目标重量等）这时就会报错 —— 内容通过后再写游戏代码。

**步骤 4：写游戏包 `games/kongrong/`**

六个文件：`package.json`（`@chags/game-kongrong`，`workspace:*` 依赖，`exports` 直连 `src/index.ts`）、`src/manifest.ts`、`src/logic.ts`、`src/art.ts`、`src/index.ts`、`src/logic.test.ts`。然后跑一次 `pnpm install` 建立 workspace 链接。

```typescript
// src/logic.ts —— 纯逻辑：不碰 Phaser，可以直接单测
export function placeLevel(content: AllusionContent): PlaceLevel {
  return PlaceLevelSchema.parse(stageScript(content, 'place'));
}
```

```typescript
// src/index.ts —— defineGame 自动装上分幕故事与典故卡
export default defineGame({
  manifest,
  drawBeat,
  gameplay: (ctx, session) => ({
    entry: SCENE_KEYS.place,
    scenes: [
      createPlaceScene(ctx, {
        level: placeLevel(ctx.content),
        session,
        nextSceneKey: SCENE_KEYS.reward,
        drawPiece,
        drawOrb,
        reveal: ctx.content.keyMoment.reveal,
      }),
    ],
  }),
});
```

**步骤 5：外壳注册两处**

`apps/site/src/registry.ts` 加一行 `kongrong: () => import('@chags/game-kongrong')`；`apps/site/package.json` 加依赖。`registration.test.ts` 会强制「内容目录、注册表、懒加载入口」三方一致。

**步骤 6：补端到端用例**

在 `e2e/smoke.spec.ts` 加一条真实操作通关用例（拖拽坐标直接从内容 JSON 读，不手抄）；双语载入与 autoplay 用例会枚举内容目录，自动覆盖新典故。

**步骤 7：收尾验证**

```bash
pnpm verify     # 六连跑全绿
pnpm e2e        # 真实鼠标操作 + autoplay 都过
pnpm audit:i18n # 文案 / 版面有改动时，人工看一眼两种语言下的每个画面
```

**输出**：大厅多一张按 `yearApprox` 排序的典故卡；构建产物多一个几 KB 的独立懒加载 chunk（Phaser 仍是共享 chunk）；图鉴可收集典故卡。

---

## 最佳实践 / 常见陷阱

- **Phaser 实例必须用 `shallowRef` / `markRaw` 持有**：`ref` 会深度代理整个 Phaser 对象图（场景、纹理、WebGL 上下文），轻则卡顿重则抛错。
- **离场必须 `await unmount()`**（内部 `game.destroy(true)`）：宿主加 `disposed` 标记，不放 `<KeepAlive>` / `<Transition>`；编辑 Phaser 场景时整页刷新，否则 HMR 会叠出多个 canvas。
- **逻辑层禁用 `Math.random` 与 `Date.now`**（lint 强制）：时钟从 `services.now()` 或构造注入，保证测试可复现。
- **长按 / 等待类进度按墙钟计时，不累加帧间隔**：Phaser 在低帧率时钳制 delta，慢手机上「按住 6 秒」会累积不到 6 秒。
- **快速 projectile 命中按「一帧扫过的线段」判定**，并取沿弹道最先碰到的目标（点判定会漏、按垂直距离会选错）。
- **内容数值约束写进 schema refine**：tap 强制整除（否则永远点不满）、substitution 用背包校验「容差内可通关」（否则可凑不出）。
- **新增内容要三处对账**：内容 JSON / `entries/index.ts` / `registry.ts`（+ apps/site 依赖），`registration.test.ts` 会兜底；`manifest.id` 与内容 `id` 不一致时挂载即抛错。
- **屏幕文字按英文长度设限**（`story.text ≤ 90 字符`），长内容放进 `narration` 交给 TTS；英文长句是排版问题的高发区。
- **零失败与宽松星级**：放错弹回不惩罚；星星门槛宽（错 ≤ 1 次三星），对小朋友永远正向。
- **游戏内禁止直接 `localStorage` / `fetch`**：一律走 `GameContext.services`，这是日后接小游戏 / 云存档的唯一低成本出口（当前未启用）。

---

## 常见问题

| 问题 | 解决方案 |
|------|---------|
| `pnpm install` 报找不到 workspace 依赖 / `workspace:*` 无法解析 | 用错包管理器了；删 `node_modules` 后用 pnpm 重装，全仓统一 pnpm |
| `vue-tsc` 报 `ERR_PACKAGE_PATH_NOT_EXPORTED: './lib/tsc'` | TypeScript 被升级到 7.x 了；仓库刻意锁 `~5.9.3`（vue-tsc 依赖该子路径），恢复锁定版本，勿 `pnpm add typescript@latest` |
| 端口 5183 被占用 | `strictPort: true` 会直接报错；停掉占用进程（改端口需同步 e2e 的 baseURL，更推荐前者） |
| `pnpm e2e` 报没找到浏览器 | 先执行 `npx playwright install chromium`（CI 用 `--with-deps chromium`） |
| `pnpm size` 报 `ENOENT ... apps/site/dist/index.html` | size 读构建产物，先 `pnpm build`；`pnpm verify` 内部顺序已排好 |
| `pnpm dist:apk` 报 `Unsupported class file major version 69` | JDK 25 超出 Gradle 8.14 支持范围；装 JDK 17–24，或用 `CHAGS_JDK` 环境变量指定 |
| 进度存在哪里？会丢吗？ | 本机 IndexedDB（无账号、不同步）；刷新 / 重开都在，清浏览器数据或换设备会丢；云存档只需替换 `ProgressStore` 实现 |
| 游戏打不开，界面上只有一句「这个典故暂时打不开」 | 技术详情在 `window.__chags.lastError` 与控制台；多为内容 / 关卡数据校验失败，跑 `pnpm content:check` 定位 |
| 有题库，为什么通关后不答题？ | 刻意不挂「每局结束」——与「少写字、多动手」冲突；quiz 模板与双语题数据已就位，等「到期复习」入口接线 |
| 慢设备上按住奔跑进度不对？ | 已改按墙钟计时并有 4 倍 CPU 降速的 Playwright 用例防回归；不要在逻辑层用帧 delta 累积进度 |

---

## AI 使用建议

1. **先读契约再动手**：修改任何代码前先看 `packages/game-kit/src/contract.ts`（GameModule / GameContext / 事件协议）与 `packages/content` 的 zod schema；游戏包与外壳只通过契约耦合，不要互相直接引用。
2. **新增典故按「内容先立住」的顺序**：先写典故 JSON + 英文补丁并跑 `pnpm content:check`，再复用现有模板写游戏包（`defineGame` 三段式），最后在外壳 `apps/site/src/registry.ts` 注册。
3. **三处对账别遗漏**：内容 JSON / `entries/index.ts` / `registry.ts`（+ apps/site 依赖）必须一致，`registration.test.ts` 会兜底校验；`manifest.id` 与内容 `id` 不一致时挂载即抛错。
4. **遵守平台边界与测试约束**：逻辑层禁用 `Math.random` / `Date.now`（时钟走 `services.now()`），游戏内不直接碰 `localStorage` / `fetch`；Phaser 实例用 `shallowRef` / `markRaw` 持有、离场 `await unmount()`。
5. **以门禁为准**：改动完成前跑 `pnpm verify`（typecheck → lint → test → content:check → build → size）与 `pnpm e2e`；双语 / 版面有改动再跑 `pnpm audit:i18n` 人工巡检。

---

## 相关技能

- **vue3-map-dashboard** — Vue 3 + Vite + TypeScript 前端工程（同批技能，技术栈与本项目外壳一致）：[../../demos/vue3-map-dashboard/SKILL.md](../../demos/vue3-map-dashboard/SKILL.md)
- **photo-sphere-viewer** — 浏览器端 Three.js 全景查看器（同为 TypeScript / Vite 构建的 WebGL 应用）：[../../3d/photo-sphere-viewer/SKILL.md](../../3d/photo-sphere-viewer/SKILL.md)
- **bamboobuddy** — 同一作者的姐妹项目（同样的 Phaser 4 + Vue 3 双栈与 `pnpm verify` 门禁）：[../bamboobuddy/SKILL.md](../bamboobuddy/SKILL.md)
- **docker-compose** — 静态站点/后端依赖的容器化部署（可选）：[../docker-compose/SKILL.md](../docker-compose/SKILL.md)

---

## 参考资源

- [CHAGS GitHub 仓库](https://github.com/znlgis/CHAGS) — 源码、Issue 与 Release
- [CHAGS 项目教程（16 章）](https://znlgis.github.io/others/CHAGS/) — 从概述到踩坑记录的完整中文教程
- [Phaser 4 官方站点](https://phaser.io/) — 游戏引擎文档与 API
- [Vue 3 文档](https://vuejs.org/) / [Pinia](https://pinia.vuejs.org/) — 外壳技术栈
- [Vitest](https://vitest.dev/) / [Playwright](https://playwright.dev/) — 测试体系
- [Tauri](https://tauri.app/) / [Capacitor](https://capacitorjs.com/) — 桌面与安卓壳
