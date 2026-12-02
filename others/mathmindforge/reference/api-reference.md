# mathmindforge — API 参考

> 本文是 [../SKILL.md](../SKILL.md) 的补充参考：收录完整的类型、参数、命令与示例。先读 SKILL.md 的高频用法，需要细节时再按小节查本文。

## Contents

- 核心 API 与契约

---

## 核心 API 与契约

### 五个契约文件（packages/game-kit）

`@mmf/game-kit` 不写业务，只定义外壳、关卡模块、模板运行时与审计脚本之间必须共同遵守的形状：

| 文件 | 定义什么 |
|------|---------|
| `ids.ts` | 一行 re-export `@mmf/content/ids`，避免 id 常量出现两份事实 |
| `runtime.ts` | `LevelManifest` / `LevelContext` / `LevelModule` / `LevelRuntime` / `LevelAction` / `RunSnapshot` / `Verdict` |
| `events.ts` | `LevelEventMap` 与 `DebugOptions` |
| `save.ts` | `SaveData` / `LevelProgress` / `EvidenceDraft` / `EvidenceEvent` / `ArtifactSummary` |
| `services.ts` | `PlatformServices` 与它包含的七个能力接口 |

关卡模块的契约只有五个成员：

```ts
export interface LevelModule {
  manifest: LevelManifest;
  createRuntime(detail: LevelDetail, opts: RuntimeOptions): LevelRuntime;
  mount(ctx: LevelContext, runtime: LevelRuntime): Promise<void>;
  unmount(): Promise<void>;
  pause(): void;
  resume(): void;
}
```

关键决定是 **`createRuntime` 在渲染之前就能拿到完整运行时**：外壳可以先建 runtime、再渲染作答面板（`AnswerDock` 只需要 `runtime`、`detail` 与 `detail.tools`）、最后才 `mount` 画布。无画布关卡的 chunk 里因此可以完全没有 Phaser。

### 运行时：dispatch 是唯一写入口

```ts
export interface LevelRuntime {
  readonly detail: LevelDetail;
  snapshot(): RunSnapshot;
  subscribe(listener: (snapshot: RunSnapshot) => void): () => void;
  dispatch(action: LevelAction): Promise<ActionResult>;
  /** 自动通关：内部仍逐条 dispatch，不允许直接改状态 */
  autoplay(): Promise<ActionResult>;
  reset(): Promise<void>;
}
```

`ActionResult` 把「运行时拒绝了动作」与「判定没通过」分开：`ok: false` 表示动作本身不合法（`message` 是给人看的短句）；`ok: true` 而 `verdict.passed === false` 是正常流程，不是错误。

动作表集中在 `ActionPayloadMap`，再用映射类型折叠成可辨识联合。**`type` 的前缀就是 `ToolId`**，所以统计「这件工具被用了几次」只需要切前缀：

```ts
export type LevelAction = {
  [K in keyof ActionPayloadMap]: { type: K; payload: ActionPayloadMap[K] };
}[keyof ActionPayloadMap];

export interface ActionPayloadMap {
  'pattern/inspect': { index: number };
  'pattern/setCycle': { cycle: string[]; transform: PatternTransform };
  'construct/place': { piece: PiecePlacementInput };
  'rule/place': { block: ProgramBlock; at: number };
  'knob/set': { key: string; value: number };
  'probe/sample': { n?: number };
  'counter/edit': { patch: CounterPatch };
  'run': Record<string, never>;
  'submit': Record<string, never>;
  'reset': Record<string, never>;
}
```

三条纪律：先加类型、再加处理分支、最后才让 UI 派发；表里只放**已实现**的动作（不要保留「计划中的动作」，否则 `dispatch` 的 `default` 分支会变成垃圾桶）；宿主动作（`run` / `submit` / `reset`）没有前缀，不属于任何工具。

### 判定：Verdict 与三道门

```ts
export interface Verdict {
  passed: boolean;
  stamps: StampId[];
  failure?: FailureReport;
  missingEvidence: EvidenceRequirement[];
  metrics?: Record<string, number>;
  artifacts: ArtifactSummary[];
  /** 迁移门的逐变体结果；没有迁移门的关卡不出现 */
  variantResults?: { id: string; passed: boolean }[];
}
```

`submit` 分支把「三道门」写成代码，**顺序本身就是需求**：

1. 一件产物都没有：返回 `missingEvidence`（审计 A1 要求无工具提交必须被拒且带缺失证据）；
2. 有产物：先跑结构校验。真实错误必须优先于缺步骤提示，否则写好的失败反馈会被 `missingEvidence` 顶掉；
3. 结构正确但证据步骤没走完：仍按缺失证据处理（守住 A8）；
4. 通过后跑迁移门：逐个变体验一遍，失败时 `failure.class` 取模板声明的迁移失败类，并带 `variantId`。

`FailureReport` 让失败可指向具体位置，而不是一句「错了」：

```ts
export interface FailureCause {
  kind: 'cell' | 'step' | 'constraint' | 'variant' | 'claim' | 'sample';
  ref: string;
  messageKey: string;
  params?: Record<string, string | number>;
}

export interface FailureReport {
  class: string;
  variantId?: string;
  causes: FailureCause[];
}
```

### 平台出口（packages/game-kit/src/services.ts）

```ts
export interface PlatformServices {
  storage: ProgressStore;
  evidenceStore: EvidenceStore;
  audio: AudioBus;
  files: FileBus;
  preferences: Preferences;
  lifecycle: LifecycleBus;
  telemetry: Telemetry;
  now(): number;
}
```

`now()` 可注入，才让「连续几天」这类规则能在单测里复现。存档形状由 `SAVE_SCHEMA_VERSION`（当前为 1）与 `SaveData` 定义，运行时只产出 `EvidenceDraft`，`id` / `profileId` / `at` 由外壳补齐后成为 `EvidenceEvent`。

### 内容模型：摘要 + 详情两半

| | 摘要 `levels/<id>.json` | 详情 `details/<id>.level.json` |
|---|---|---|
| 谁需要 | 大厅、星图、推荐逻辑 | 进入关卡之后 |
| 典型字段 | `title` / `emoji` / `band` / `thread` / `tools` / `difficulty` / `unlock` | `levelScript` / `tools` / `evidencePlan` / `solutions` / `negativeSamples` / `variants` / `feedback` |
| 体积 | 一关约 0.5–1 KB | 一关约 5–15 KB（含 2 解 + 3 负例 + 2 变体） |
| 加载 | 静态 import，随内容包进首屏 | 动态 import，按关切 chunk |

`packages/content/src/schema.ts` 用 zod 4 写成，第一原则是 `.strict()`：未知字段直接报错而不是被静默剥掉——写错字段名（例如 `thinking_target`）时，静默剥掉会变成「字段没生效但校验通过」。摘要的几条硬上限：`title` ≤ 24 字、`thinkingTarget` ≤ 40 字、`estimatedMinutes` 3–15、难度四轴各 1–5。

运行时**不跑 zod**（否则 zod 会进首屏），只做 id 一致性断言：

```ts
export async function loadLevel(id: ShippedLevelId): Promise<LevelDetail | null> {
  const summary = getLevelSummary(id);
  if (!summary) return null;              // 未发布 / 未知 id 的正常路径，调用方回星图
  const loader = LOADERS[id];
  if (!loader) return null;
  const raw = await loader();
  const detail = (raw && typeof raw === 'object' && 'default' in raw ? raw.default : raw) as LevelDetail | null;
  if (!detail) throw new Error('关卡详情为空：' + id);
  if (detail.id !== id) throw new Error('关卡详情 id 不一致：' + id);
  return detail;
}
```

### 六个模板与六件工具

工具（`TOOL_IDS`）是作答原语，模板（`TEMPLATE_IDS`）决定画布与判定，两者多对多：

| 模板 | 画布 | 默认工具 | 判定核心 |
|------|------|---------|---------|
| `pattern` | 序列带 / 墙 / 积木路 | pattern + construct | 规则补全 + 换表征迁移 |
| `rule` | 网格地图 | rule + counter | 程序执行 + 变体泛化 |
| `construct` | 网格 / 等距板 / 表格图 | construct + counter | 约束满足 + 多解 + 不可能证书 |
| `simulate` | 简化城镇 / 队列 | knob + probe | 预算内指标 + 换种子稳健 |
| `experiment` | 对局 / 数据面板（可无画布） | probe（可按关加 knob / construct / rule） | 大样本比例 + 证据充分 |
| `argue` | 结构 / 图表（可无画布） | counter + probe + 论证板 | 证书可检验 + 边界解释 |

`packages/templates` 对每个模板都导出三个子路径（`./<t>`、`./<t>.logic`、`./<t>.runtime`）加统一的 `./verifiers`，纯逻辑与运行时分开导出，是为了让审计脚本只 import logic 而不把 Phaser 拖进来。

常量层 `packages/content/src/ids.ts` 是全部 id 的唯一事实来源，刻意不含 zod、不含内容 JSON：

```ts
export const BANDS = ['k', 'g13', 'g46', 'g79', 'g1012'] as const;
export const THREADS = ['structure', 'algorithm', 'modeling', 'data'] as const;
export const TOOL_IDS = ['pattern', 'rule', 'construct', 'knob', 'probe', 'counter'] as const;
export const TEMPLATE_IDS = ['pattern', 'rule', 'construct', 'simulate', 'experiment', 'argue'] as const;
export const STAMP_IDS = ['constraint', 'simple', 'transfer', 'argument'] as const;
export const EVIDENCE_PHASES = [
  'observe', 'hypothesize', 'construct', 'run', 'result', 'revise', 'generalize', 'argue',
] as const;
```

两套关卡 id 的语义不同，新增关卡要**同时**加进两个数组：`LEVEL_IDS` 是 5 学段 × 4 主线的目标矩阵（内容 schema 用它做 `z.enum`），`SHIPPED_LEVEL_IDS` 是本次发布包含哪些关（星图、注册表、单测、e2e、内容体检都以它为准）。

