# chags — API 参考

> 本文是 [../SKILL.md](../SKILL.md) 的补充参考：收录完整的类型、参数、命令与示例。先读 SKILL.md 的高频用法，需要细节时再按小节查本文。

## Contents

- 核心契约与机制

---

## 核心契约与机制

### 契约层（packages/game-kit/src/contract.ts）

```ts
export interface GameManifest {
  id: string;                        // 必须与内容 JSON 的 id 一致
  title: string;
  version: string;                   // semver，用于存档迁移
  template: TemplateId;              // 主玩法模板 id
  orientation: 'portrait' | 'landscape';
  designSize: { width: number; height: number };   // 逻辑分辨率 750×1334（DESIGN 常量）
  ageRange: [number, number];
  sessionSeconds: [number, number];
  skills: string[];
  curriculum: { dynasty: string; yearApprox?: number; figures: string[] };
  assets: { cover: string };         // 当前全部 'none'（零图片资源，画面由代码绘制）
}

export interface GameModule {
  manifest: GameManifest;
  mount(ctx: GameContext): Promise<void>;   // 内部 new Phaser.Game(...)
  unmount(): Promise<void>;                 // 必须 game.destroy(true)，零全局残留
  pause(): void;                            // game.loop.sleep()
  resume(): void;                           // game.loop.wake()
}

export interface GameContext {
  container: HTMLElement;
  manifest: GameManifest;
  content: AllusionContent;          // 已是目标语言的翻译结果，游戏内不存在语言分支
  services: PlatformServices;        // 存档 / 音频 / 生命周期 / 分享 / 遥测
  locale: 'zh-CN' | 'en';
  reducedMotion: boolean;
  debug?: DebugOptions;              // ?autoplay=1&seed=... 解析结果
  emit<K extends keyof GameEventMap>(type: K, payload: GameEventMap[K]): void;
  requestExit(): void;               // 把控制权交还外壳
}
```

`PlatformServices` 是唯一的环境出口：`storage`（ProgressStore，Web 端为 IndexedDB）、`audio`（unlock / play / tone / speak / stopSpeech / setMuted）、`lifecycle`、`share`、`telemetry`（默认 no-op）、`now()`。游戏内禁止直接 `localStorage` / `fetch`。

### 事件协议（GameEventMap）

`session:start` / `scene:enter` / `beat:enter` / `choice:made` / `hint:used` / `level:complete` / `card:unlocked` / `session:exit` 八个事件同时打给四个消费者：外壳（`level:complete` 写入存档）、调试桥（`window.__chags.events`，生产也开着）、端到端测试（按事件序列断言流程）、遥测（只做本地缓冲）。模板还会用 `beat:enter:<id>` 报告每一幕、每个槽位、每条里程碑。

### defineGame：三段式装配

```ts
export interface GameDefinition {
  manifest: GameManifest;
  drawBeat?: (g, index, rect) => void;   // 分幕插图：每个典故自己画
  gameplay: (ctx: GameContext, session: SessionState) => GameplayStage;
}
// GameplayStage = { entry: string; scenes: SceneType[] }

export function defineGame(definition: GameDefinition): GameModule;
```

`mount()` 内部按「分幕故事 + 玩法场景（一到多个）+ 典故卡」组装场景列表并启动 Phaser；游戏包只回答「怎么画、怎么拼」。一个真实例子（刻舟求剑的 `src/index.ts`，省略 import）：

```ts
export default defineGame({
  manifest,
  drawBeat,
  gameplay: (ctx, session) => ({
    entry: SCENE_KEYS.mark,
    scenes: [
      createMarkScene(ctx, {
        level: markLevel(ctx.content),      // 关卡数据从内容 JSON 取，不写死数字
        session,
        nextSceneKey: SCENE_KEYS.reward,
        titleKey: 'scene.mark',
        waterY: WATER_TOP,
        drawWorld: (g, state) => drawWorld(g, state),
        drawFinale: (g, state) => drawFinale(g, state),
        reveal: ctx.content.keyMoment.reveal,
      }),
    ],
  }),
});
```

### 内容模型（packages/content）

典故是一份 JSON，由 `AllusionSchema`（zod）在被 import 时构建期解析，字段错误立刻抛错。以下为结构节选（以刻舟求剑为例）：

```jsonc
{
  "id": "kezhou",                              // 小写字母 / 数字 / 连字符
  "kind": "fable",                             // history | myth | legend | fable
  "title": "刻舟求剑", "pinyin": "kè zhōu qiú jiàn",
  "dynasty": "战国", "era": "战国·寓言", "yearApprox": -239,   // 公元前为负数
  "figures": ["楚人"],
  "source": { "book": "《吕氏春秋·察今》", "quote": "楚人有涉江者……" },
  "moral": "世界一直在动，记号要刻在不动的地方。",               // ≤ 90 字，孩子能听懂
  "keywords": ["变化", "记号", "找回来"],
  "story": [ /* 2–6 幕：每屏一句话（text ≤ 90 字符）+ 更长的旁白 narration */ ],
  "keyMoment": { "beatId": "s2", "question": "……", "options": [ /* 恰好 1 个 isCanonical */ ], "reveal": "……" },
  "misconceptions": [ "在哪儿做的记号，就在哪儿下水" ],          // ≥ 1 条
  "quiz": [ /* ≥ 2 题，至少 1 道 transfer 迁移题 */ ],
  "game": { "template": "mark", "stages": [ { "template": "mark", "levelScript": { /* 模板 schema 校验 */ } } ] }
}
```

schema 末尾五条 `refine` 把教学要求变成数据约束：answer 下标越界拒绝；`keyMoment` 恰好一个标准答案；`keyMoment.beatId` 必须命中 story 某一幕；story 的 beat id 不能重复；quiz 至少一道 transfer 题（记忆题证明「记得」，迁移题验证「理解」）。

`stages` 支持一个典故由多段模板拼成（盘古 = tap 撑天 + place 化身；大禹 = tap 筑堤 + trace 疏河）。`stageScript(content, template)` 取脚本、缺失即早失败。

### 玩法模板（packages/templates）

模板 = 交互原语 + 循环 + 纯逻辑判定（`*.logic.ts`）+ 外置绘制回调（`drawStage` / `drawPiece` / `drawWorld` …）。工厂函数返回场景类，画面完全由游戏包绘制 —— 同一个 tap 循环下，盘古撑天、精卫投石、夸父奔跑、愚公挖山，四段画面毫不相干。

| 模板 | 交互原语 | 代表典故 |
|------|---------|---------|
| `story` | 分幕绘本 + 旁白（全部游戏共用开场） | 全部 |
| `substitution` | 拖拽 + 水痕：等量代换 | 曹冲称象 |
| `tap` | 连点 / 长按推进进度 | 盘古 / 精卫 / 夸父 / 愚公 / 大禹 |
| `place` | 把东西拖到该去的地方 | 盘古化身 / 女娲补天 / 杞人忧天 |
| `aim` | 拉弓瞄准射击 | 后羿射日 / 百步穿杨 |
| `sort` | 分类归位（可带「先尝后分」） | 神农尝百草 |
| `trace` | 手指划路，按顺序过锚点 | 大禹治水 |
| `wait` | 以「不动作」为玩法（终点可延后但永远等得到） | 太公钓鱼 |
| `mark` | 记号与参照系（会动的记号找不到东西） | 刻舟求剑 |
| `split` | 说法与实质的对照 | 朝三暮四 |
| `burrow` | 挖洞应对危险波次 | 狡兔三窟 |
| `beacon` | 点火装置监视阈值 | 烽火戏诸侯 |
| `butcher` | 按关节拆解（顺序敏感） | 庖丁解牛 |
| `ruse` / `siege` / `borrow` / `stillness` / `window` | 三十六计第一~四辑的交互原语（以计策语义命名） | 三十六计组 |
| `show` / `twoline` / `read` / `matchup` | 表演性对照、双线并置、文本解读、配对 | 三十六计组 |
| `probe` / `lure` / `chase` | 试探、诱敌、追逐 | 三十六计组 |
| `swap` / `chain` | 调换与连锁（可与其他模板拼成多段 `stages`） | 三十六计组 |
| `story` / `reward` | 共用开场（分幕绘本 + 旁白）/ 结尾典故卡 | 全部 |

数据登记规则「场景可专属、数据必登记」：beacon（烽火戏诸侯）、butcher（庖丁解牛）的场景在各自游戏包里，但关卡数据登记在 `templateSchemas` 注册表 —— `content:check` 的双语校验与 schema 体检才能覆盖它们。

三条贯穿所有模板的行为规则：逐帧重画（游戏包在一个 `drawXxx` 回调里画整个世界）；autoplay 走与真实操作**相同**的内部方法；零失败（放错弹回、不判错、不扣分，仅刻意体验的动作计 `mistakes`）。

### 存档与复习调度（packages/progress）

```ts
export const SAVE_SCHEMA_VERSION = 1;
export const REVIEW_INTERVALS_DAYS = [1, 3, 7, 21, 60];   // 简化版 SM-2：答对升级、答错降级
export function gradeFromScore(correct: number, total: number): 0 | 1 | 2 | 3;  // ≥ 60% 即 2 级
```

- `ProgressManager` 是存档唯一入口：不可变更新、`stars: Math.max(...)`（重玩不掉星）、`due()` 查询到期；
- 构造注入 `ProgressStore` 与 `clock()`，坏档安全降级为空档，测试可在内存里跑；
- 现状：星星与图鉴已接线；quiz 模板与 `recordReview` 已实现，但到期复习的 UI 入口尚未接线（阶段 1 遗留，接入路径见教程第 10 章）。

### 双语实现（packages/i18n + content/i18n）

中文是基准语言；`packages/content/src/i18n/en/<id>.json` 是结构镜像的翻译补丁（只写需翻译字段，数组按索引对齐），在 `i18n/index.ts` 注册。外壳调用 `getAllusion(id, locale)` 合并后交给游戏 —— 游戏代码零语言分支，新增语言 = 加补丁 + 界面文案表。`content:check` 校验缺键、结构不一致、合并后超 schema，并用 CJK 扫描抓漏翻字段。

---

