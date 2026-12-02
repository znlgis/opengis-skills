# my-opencode-deepseek-config — API 参考

> 本文是 [../SKILL.md](../SKILL.md) 的补充参考：收录完整的类型、参数、命令与示例。先读 SKILL.md 的高频用法，需要细节时再按小节查本文。

## Contents

- 单模型与四档 thinking

---

## 单模型与四档 thinking

本仓库只使用 **一个模型** `deepseek/deepseek-flash`（V4.1 Flash，原生多模态），不引入任何其他模型。Agent 之间的差异只有一个维度——**思考档位**，用模型 variant 表达：

| 档位 | 模型引用 | 机制 | 典型 Agent |
|------|----------|------|------------|
| 省（trivial） | `deepseek/deepseek-flash` | body `{"thinking":{"type":"disabled"}}` + `temperature: 0` | `orchestrator`/`explore`/`librarian`/`vision` |
| 低（routine） | `deepseek/deepseek-flash#low` | thinking 开 + `settings.reasoningEffort: low` | `light-orchestrator`/`consultant`/`ui-builder` |
| 高（deep） | `deepseek/deepseek-flash#high` | thinking 开 + `settings.reasoningEffort: high`（上游默认档） | `planner`/`deep-worker`/`solo` |
| 顶（escalation） | `deepseek/deepseek-flash#max` | thinking 开 + `settings.reasoningEffort: max` | `oracle`/`reviewer`（仅升级、只读） |

思考强度由两个**请求参数**控制，且都声明在 `opencode.jsonc` 的**模型层**：

- **thinking 开关**：`{"thinking":{"type":"enabled"|"disabled"}}`，是**请求体（body）字段**
- **thinking 强度**：`settings.reasoningEffort`（配置里 camelCase，线上是 `reasoning_effort`）——这是 aisdk 层唯一会转成 `reasoning_effort` 的路径

```jsonc
"providers": {
  "deepseek": {
    "models": {
      "deepseek-flash": {
        "body": {
          "thinking": { "type": "disabled" },
          "temperature": 0
        },
        "capabilities": {
          "tools": true,
          "input": ["text", "image"],
          "output": ["text"]
        },
        "variants": [
          { "id": "low",  "settings": { "reasoningEffort": "low" },  "body": { "thinking": { "type": "enabled" } } },
          { "id": "high", "settings": { "reasoningEffort": "high" }, "body": { "thinking": { "type": "enabled" } } },
          { "id": "max",  "settings": { "reasoningEffort": "max" },  "body": { "thinking": { "type": "enabled" } } }
        ]
      }
    }
  }
}
```

> **写法陷阱：** `thinking`/`temperature` 写进 `settings` 不生效（openai-chat 协议不实现该 option）；`reasoningEffort` 写进 Agent 的 `options` 也不生效（`options` 只落到 `request.body`）。两者都必须写在模型层：toggle 进 `body`、effort 进 `settings`。Agent frontmatter 里不再出现任何思考参数。

模型 ID 命名规则是 `provider_id/model_id`，variant 用 `#` 后缀——本仓库只有 `deepseek/deepseek-flash`、`#low`、`#high`、`#max` 四个引用。

**官方语义要点**（以 OpenCode v2 thinking_mode 文档为准）：思考模式默认打开、effort 默认 `high`，所以只有默认档（显式 `disabled`）真能省 reasoning token；`#high` 只是把默认值写明，`#low` 是唯一的低档，`#max` 是唯一高于默认的档位。思考模式**不支持** `temperature`/`presence_penalty`/`frequency_penalty`（传入不报错也不生效）；`top_p` 只在思考模式下生效（有效范围 0.95–1.0），所以本配置不设 `top_p`。

---

