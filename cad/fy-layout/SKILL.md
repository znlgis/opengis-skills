---
name: fy-layout
description: "Use when writing C# plugins for the FeiYang LightCAD/LightBIM platform (construction site layout) — ILcPlugin registration, ElementType with fixed GUID, [CommandClass]/[CommandMethod] commands, TabItem ribbon menus, 2D Action plus Shape/Solid Provider pairs for fence, lawn, foundation pit, road, prefab house. Also for \"LightCAD.Core reference not found\" build errors, plugins that load but show no commands, and 2D shapes rendering with empty 3D solids."
license: MIT
metadata:
  category: cad
  tags: "2d, 3d, cad, dotnet, csharp, bim, construction, dwg, dxf"
---

> **项目地址：** <https://github.com/znlgis/FY_Layout>
>
> **所属平台：** 飞扬集成设计平台（LightCAD / LightBIM）
>
> **许可证：** CC-BY-NC 4.0（README「授权协议」章，非商业使用）
>
> **包管理器：** 无 NuGet 包——直接引用仓库内 `Libs/` 下的飞扬平台 DLL + 主程序 `飞扬主程序/lightcad.EXE`
>
> **最新版本：** 无 Release/Tag，以 `master` 为准（最后提交 2026-01-27，见 [commits](https://github.com/znlgis/FY_Layout/commits/master)，截至 2026-11）；插件工程（`QdLayout`）与平台目标为 `net8.0-windows`，引用平台 DLL 时保持同一 TFM，不要混用其它 .NET 版本的 SDK DLL
>
> **配套教程：** <https://znlgis.github.io/cad/LightCAD/>（飞扬平台 20 章）

## 概述

FY_Layout 是飞扬集成设计平台（LightCAD）的 **场地布置二次开发插件示例**，面向建筑工程设计行业，提供二维绘制与三维建模的完整插件示例源代码。该项目演示了如何基于飞扬平台 SDK 进行 C# 插件开发，涵盖元素定义、命令注册、2D/3D Action 编写及形状/实体 Provider 实现等核心流程。

项目包含两个核心模块：

| 模块 | 项目名 | 说明 |
|------|--------|------|
| 插件主体 | `QdLayout` | 场布插件——元素类型定义、命令注册、UI 菜单、2D/3D Action 实现 |
| 形状提供者 | `QdLayoutProvider` | 元素的二维形状（Shape）和三维实体（Solid）生成逻辑 |

**技术栈：**

- 开发语言：C#
- 目标框架：.NET 8.0（net8.0-windows）
- 开发环境：Visual Studio 2022 社区版（17.5.5+）
- UI 框架：WinForms（示例插件为 `net8.0-windows` + WinForms；平台本体 README 称 Avalonia / WinForms 双框架，Provider 工程为 `net8.0`）
- 图形引擎：SkiaSharp（2D）、ThreeJs4Net / OpenTK（3D）
- 数据格式：兼容 DWG/DXF

---

## 开发环境准备

### 前置条件

- Visual Studio 2022 社区版（17.5.5 以上）
- .NET 8.0 SDK
- 飞扬主程序（`飞扬主程序/lightcad.EXE`，项目仓库内已包含）

### 克隆与编译

```bash
git clone https://github.com/znlgis/FY_Layout.git
cd FY_Layout
# 使用 VS2022 打开 LightBIM.sln
```

### 编译与验证

```bash
# 还原（工程引用的是 Libs/ 下的本地 DLL，不是 NuGet 包）
dotnet restore LightBIM.sln

# 编译，确认 QdLayout.dll 与 Provider 都产出
dotnet build LightBIM.sln -c Debug
```

验证顺序：启动 `飞扬主程序/lightcad.EXE` → 新建图纸 → 命令行输入 `Fence`（或别名 `W`）能画出围墙 → 切三维视图能看到实体。两者都成立才说明插件与 Provider 链路完整。

### 调试方式

飞扬最新组件和启动程序为 `飞扬主程序/lightcad.EXE`。编译后使用 VS2022 **附加进程** 的方式进行断点调试。

---

## 核心 API

完整内容见 [reference/api-reference.md](reference/api-reference.md)。

## 典型工作流

### 工作流一：跑通示例插件

1. `git clone https://github.com/znlgis/FY_Layout.git`，用 VS2022（17.5.5+）打开 `LightBIM.sln`
2. 确认 `QdLayout` / `QdLayoutProvider` 引用的是 `Libs/` 下的飞扬 SDK DLL（不是 NuGet 上的同名包）
3. 生成解决方案，插件 DLL 输出到 `Build/`，Provider 输出到 `Build/Providers`
4. 启动 `飞扬主程序/lightcad.EXE`，新建图纸后在命令行输入 `Fence`（或别名 `W`）验证围栏绘制
5. 依次试 `LW`（草坪多段线）、`LWRC`（草坪矩形）、`PB`（拟建建筑），并切到三维视图确认实体生成
6. VS 菜单「调试 → 附加到进程」选中 `lightcad` 进程，在 `FenceAction.ExecCreate` 上下断点跟一遍交互

### 工作流二：新增一个场布元素（以"临时板房配电箱"为例）

1. 在 `QdLayout/` 下新建目录，按 `QdLawnDef`/`QdLawn` 复制骨架：`ElementType` 定义 + 元素类（继承 `LcElement`，实现属性读写与序列化）
2. `ElementType` 的 GUID 用 `Guid.ParseExact("…", "B")` 写死且全局唯一，`Name`/`DispalyName` 与已有元素不重名
3. 在 `QdLayoutProvider` 里加 Shape/Solid Provider：输入轮廓与参数，输出 `Curve2dGroupCollection` / `Solid3dCollection`，Provider UUID 同样唯一
4. 写 `XxxAction : ` 平台 Action 基类，实现 `ExecCreatePoly` / `ExecCreateRec` 两类交互，几何变换前先 `Clone()`
5. 在 `LayoutCmds.cs` 加 `[CommandMethod(Name = "…", ShortCuts = "…")]`，方法体只做 `new XxxAction(docEditor).ExecCreate(args); return CommandResult.Succ();`
6. 在插件入口 `ILcPlugin.Loaded()` 注册元素类型与 Action 字典，`Completed()` 里 `AppRuntime.UISystem.AddInitTabItems` 挂 TabItem/TabButton
7. 重新生成 → 启动主程序 → 命令行执行新命令 → 附加进程调试确认二维形状与三维实体都出图

---

## 常见问题

| 报错 / 现象 | 原因 | 处置 |
|------------|------|------|
| 找不到 `LightCAD.Core` 等引用 | 示例工程引用 `Libs/` 内的飞扬主体 DLL，不走 NuGet | 保留仓库原始目录结构，不要把 SDK 换成 NuGet 包 |
| 插件加载但命令不出现 | 缺少 `[CommandClass]`/`[CommandMethod]` 标注，或输出 DLL 与 `plugins.json` 指向不同目录 | 补齐标注，并确认 DLL 落在 `plugins.json` 扫描的目录 |
| 输入 `W` 出来的不是围栏 | `W` 被 `Fence`/`PlateBuilding`/`SetBuildGroup`/`PlateUBuild`/`jisuang` 共用，别名解析取决于注册顺序 | 新命令换唯一别名，不要沿用 `W` |
| 二维有线、三维空白 | Shape Provider 与 Solid Provider 是两处注册 | 检查 `QdLayoutProvider` 是否输出到 `Build/Providers` 且被主程序扫到 |
| 元素位置越改越乱 | 对 `Vector3`/曲线对象直接做变换，污染了源数据 | 变换前必须 `Clone()` |
| 菜单没挂上 | `TabItem` 在 `Loaded()` 阶段注册，此时 UI 系统尚未就绪 | 只在 `Completed()` 注册 |
| 主程序闪退且日志提到序列化 | `ElementType` GUID 被改动，老图纸读不出 | GUID 一经发布不可变，改回原 GUID |
| 附加进程断不住点 | 附加顺序或 Debug 配置不对 | 先启动 `lightcad.EXE` 再附加；插件 DLL 以 Debug 配置生成并携带 pdb |

## AI 使用建议

- **推荐工作流模式**：AI 助手开发飞扬插件应遵循「ElementType 定义 → ILcPlugin 注册 → Command 声明 → Action 实现 → Provider 生成」的五步模式。新元素先参考 `Lawn`/`Fence` 的完整实现作为模板。
- **关键注意事项**：① 每个 `ElementType` 和 Provider UUID 必须全局唯一，使用 `Guid.ParseExact(..., "B")` 格式；② 几何对象变换前必须 `Clone()`，避免修改原始数据；③ `TabItem` 在 `Completed()` 中注册，不可在 `Loaded()` 中操作 UI；④ Provider 项目与插件主体分离部署，输出到 `Build/Providers`。
- **常用代码模式**：插件骨架 = `ILcPlugin.Loaded()` 注册元素类型和 Action + `Completed()` 注册 UI 菜单。2D Action 模式 = `ExecCreatePoly`（交互式点拾取）/ `ExecCreateRec`（矩形）/ `ExecCreate`（多段线转换）。Provider 模式 = `ConvertToProviders` 注册 Shape → `ConvertToProvider` 注册 Solid → 几何生成方法返回 `Curve2dGroupCollection`/`Solid3dCollection`。

---

## 相关技能

- **lightcad** — 飞扬基础平台（LightCAD）的 C#/.NET 8 平台架构、插件体系与 DWG 读写：[../lightcad/SKILL.md](../lightcad/SKILL.md)
- **ifoxcad** — AutoCAD .NET 二次开发框架（类似的 CAD 插件开发模式）：[../ifoxcad/SKILL.md](../ifoxcad/SKILL.md)
- **xbim** — .NET BIM/IFC 框架（与建筑场布互补）：[../xbim/SKILL.md](../xbim/SKILL.md)

---

## 参考资源

- **FY_Layout 项目地址：** <https://github.com/znlgis/FY_Layout>
- **飞扬集成设计平台：** 面向建筑设计行业的开源 BIM 正向设计软件
- **技术服务：** 微信 qishou003

## 补充参考

- [reference/action-provider.md](reference/action-provider.md)
- [reference/math-api.md](reference/math-api.md)
