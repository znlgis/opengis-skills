---
name: ara3d-sdk
description: "Use when processing AEC/BIM 3D data in .NET 8 — mesh generation and transformation, SIMD-accelerated math, IFC/STEP/PLY to glTF/GLB/VIM conversion, plugin development. Ara3D-SDK: high-performance .NET 3D geometry and BIM library suite."
license: MIT
metadata:
  category: 3d
  tags: "3d, bim, aec, dotnet, csharp, geometry, simd, ifc, mesh, gltf"
---

> **项目地址：** <https://github.com/ara3d/ara3d-sdk>
>
> **NuGet 元包：** [`Ara3D.SDK`](https://www.nuget.org/packages/Ara3D.SDK) ｜ **Ara 3D 官网：** <https://ara3d.com>
>
> **许可证：** MIT ｜ **最新版本：** `1.6.2`（截至 2026-11，[GitHub Releases](https://github.com/ara3d/ara3d-sdk/releases) 与 [NuGet Ara3D.SDK](https://www.nuget.org/packages/Ara3D.SDK) 一致）｜ 版本由仓库 `Directory.Build.props` 的 `Ara3DVersion` 统一管理，所有包共享同一版本号 ｜ **默认分支：** `main` ｜ **目标框架：** `net8.0` / `net8.0-windows`

## 概述

**Ara3D-SDK** 是面向 **AEC / BIM / 数字孪生 / 三维 GIS** 场景的高性能 .NET 三维数据处理引擎与 Studio 插件框架。它有两大定位：

1. **独立的高性能三维/BIM 工具库**：加载、生成、变换、导出海量三维几何与 BIM 数据；
2. **Ara 3D Studio 桌面应用的扩展底座**：通过 `Ara3D.Studio.API` 编写生成器、修改器、命令与工具，把自研算法接入 Studio 的可视化流程图（Flow Graph）。

核心工程亮点：

| 能力 | 说明 |
|------|------|
| **统一高性能内存模型** | `Ara3D.Memory` 提供 64 字节对齐的非托管缓冲区、`ByteSlice`、内存映射文件视图，服务 SIMD 与超大数据集 |
| **SIMD 加速数学** | `Ara3D.F8`（AVX 8 宽 `float`）+ **Plato DSL** 生成的 `Vector3`/`Matrix4x4`/`Quaternion`/`Number`/`Angle` 等数学类型 |
| **不可变几何内核** | `TriangleMesh3D`/`QuadGrid3D` 的所有变换均返回新对象，天然适合函数式管线与并行 |
| **BIM 开放模式（BOS）** | 把 IFC/Revit 数据规约为列式 EAV 结构，可落地为 Parquet / DuckDB / Excel |
| **可插拔 Studio 框架** | 几十行代码写出参数化生成器或网格修改器，实时预览 |
| **零/少外部依赖** | 大多数库零外部 NuGet 依赖，便于审计与集成 |

> 一句话定位：Ara3D-SDK 是「面向 AEC 的高性能 .NET 三维数据处理引擎 + Studio 插件框架」，代码结构清晰、几乎零外部依赖，也是学习现代高性能 .NET 图形/BIM 工程的范本。

> **版本提示：** Ara3D-SDK 处于活跃开发中，具体类名与方法签名可能随版本演进。请以你实际引用的 NuGet 包版本与源码为准，并让所有 Ara3D 包保持**同一版本号**。

---

## 仓库结构（monorepo）

| 目录 | 职责 |
| --- | --- |
| `src/` | **受支持的 SDK 库**与 NuGet 元包（跨平台基础、几何、I/O、BIM、Studio API） |
| `ext/` | Windows 专属扩展：`Ara3D.IfcLoader`（原生 IFC 加载）、`Ara3D.Utils.Wpf`（WPF 辅助） |
| `apps/` | 独立桌面应用（如 BOS Browser） |
| `examples/` | 示例与用法演示（Workshop 课程、Studio 脚本示例、Tools 工具） |
| `plugins/` | 宿主插件（Bowerbird 实时脚本、Revit 加载项） |
| `integrations/` | 可选第三方适配器（如 Assimp） |
| `tests/` | NUnit 单元测试、回归测试、开发者测试 |
| `vendor/` | 必需的第三方原生库（如 `web-ifc-library.dll`） |
| `toolchain/` | 开发工具（如 IfcTypeGen），`IsPackable=false`，不打包 |
| `deprecated/` | 已不再维护的旧项目 |
| `build/` | 打包清单 `packages.txt` 与 `PackAll.proj` |
| `docs/` | 工作流、包依赖图、发布流程等文档 |

**关键原则**：只有 `src/` 与 `ext/` 下的库会被打包成 NuGet（见 `build/packages.txt`）；`toolchain/`、`tests/`、`apps/`、`examples/` 等永不进入发布产物。

---

## 四个元包与分层架构

完整内容见 [reference/api-reference.md](reference/api-reference.md)。

## 快速上手

完整内容见 [reference/api-reference.md](reference/api-reference.md)。

## Ara3D Studio 插件开发（Ara3D.Studio.API）

完整内容见 [reference/api-reference.md](reference/api-reference.md)。

## 环境准备与安装

### 环境要求

- **.NET 8 SDK**（`dotnet --version` 输出 `8.x`）；
- IDE：**Visual Studio 2022**（17.8+）、**JetBrains Rider** 或 **VS Code + C# Dev Kit**；
- **文件 I/O、IFC、WPF** 等功能需 **Windows x64**（目标框架 `net8.0-windows`，`Ara3D.IfcLoader` 依赖原生 64 位 DLL）；
- 仅做**跨平台**基础工具与几何计算（Core / Geometry）时，Linux / macOS 亦可。

> **CPU 提示：** `Ara3D.F8` 使用 **AVX**（256 位）指令，`Ara3D.Memory` 按 64 字节对齐以适配 AVX-512。现代 x64 CPU 均支持 AVX，SDK 在不支持时有回退路径，但要获得最佳性能建议使用较新的 x64 处理器。

### 目标框架（TFM）分工

| 包 | TFM | 原因 |
| --- | --- | --- |
| `Ara3D.SDK.Core` / `Ara3D.SDK.Geometry` | `net8.0` | 跨平台 |
| `Ara3D.SDK.IO` / `Ara3D.SDK` | `net8.0-windows` | I/O、BOS、IfcLoader、WPF 需 Windows |
| `Ara3D.Utils.Wpf` / `Ara3D.IfcLoader`（ext/） | `net8.0-windows` | WPF / 原生 x64 DLL |

### 通过 NuGet 引用（推荐）

```bash
dotnet new console -n MyAra3DApp
cd MyAra3DApp
dotnet add package Ara3D.SDK.Core       # 跨平台基础
dotnet add package Ara3D.SDK.Geometry   # 或几何栈
dotnet add package Ara3D.SDK            # 或完整 Windows 栈（TFM 需改为 net8.0-windows）
```

对应 `.csproj`：

```xml
<Project Sdk="Microsoft.NET.Sdk">
  <PropertyGroup>
    <OutputType>Exe</OutputType>
    <!-- 引用 Ara3D.SDK / Ara3D.SDK.IO 时改为 net8.0-windows -->
    <TargetFramework>net8.0-windows</TargetFramework>
    <ImplicitUsings>enable</ImplicitUsings>
    <Nullable>enable</Nullable>
    <!-- F8/SIMD 与部分 IO 使用 unsafe 指针，必须开启 -->
    <AllowUnsafeBlocks>true</AllowUnsafeBlocks>
  </PropertyGroup>
  <ItemGroup>
    <PackageReference Include="Ara3D.SDK" Version="1.6.2" />
  </ItemGroup>
</Project>
```

也可只引用单个库以缩小依赖面（请保持版本一致）：

```xml
<PackageReference Include="Ara3D.Collections" Version="1.6.2" />
<PackageReference Include="Ara3D.Geometry" Version="1.6.2" />
<PackageReference Include="Ara3D.IO.PLY" Version="1.6.2" />
<PackageReference Include="Ara3D.BimOpenSchema.IO" Version="1.6.2" />
```

> `Ara3D.IfcLoader` 需 `web-ifc-library.dll`（来自仓库 `vendor/`）出现在输出目录，通过 NuGet 引用时会随包携带；平台须为 **x64 Windows**。

### 从源码构建（二次开发）

仓库提供一组 Windows 批处理脚本（底层即 `dotnet build`/`test`/`msbuild`）：

```bat
build.bat              :: 构建整个解决方案（Debug）
build.bat Release      :: Release 构建
test.bat               :: 运行完整测试套件（含 Slow）
test.bat fast          :: 全部区域，跳过 Slow 的文件 I/O 测试
test.bat geometry      :: 只跑某区域（all|sdk|geometry|bim|devtools|knownissues）
pack.bat               :: 从 build/packages.txt 打包所有 NuGet（Release）
```

打出的 `.nupkg` 写入被 gitignore 的 `artifacts/` 目录。在自己的项目引用本地构建包：

```bash
dotnet nuget add source /path/to/ara3d-sdk/artifacts --name ara3d-local
dotnet add package Ara3D.SDK --version 1.6.2 --source ara3d-local
```

---

## 几何与网格建模（Ara3D.Geometry）

### 不可变链式管线

```csharp
var mesh = PlatonicSolids.TriangulatedCube
    .Scale(new Vector3(2, 1, 1))
    .RotateY(Angle.Degrees(45))
    .Translate(new Vector3(0, 0, 5));
```

`Scale`/`Rotate`/`RotateY`/`Translate` 均返回**新对象**（不可变），便于链式与并行。

### 自定义变形与程序化几何

```csharp
// 用 Deform 做自定义逐点变形（如扭转）
var twisted = mesh.Deform(p => /* 依据 p 归一化位置返回新位置 */);

// 基本体、曲线、扫掠（Sweep）、旋转成型（Revolve）
var profile = Curves.Circle.RotateX(0.25f.Turns());
var path    = Curves.Helix(height: 3, revolutions: 3);
QuadGrid3D tube = profile.Sample(16).Sweep(path.GetTransforms(16), connectU: true, connectV: false);
TriangleMesh3D cylinder = Primitives.Cylinder(sides: 32, radius: 1, height: 3, segments: 1).Triangulate();
```

常用高层辅助：`PlatonicSolids`（`TriangulatedCube`/`Icosahedron`…）、`Primitives.Cylinder(...)`、`Curves.Circle`/`Curves.Helix(...)`（`.Sample(n)` 采样、`.GetTransforms(n)` 生成沿路径坐标系）。

### 空间查询

- `Bounds3D`（包围体）：`mesh.Bounds` 提供 `Min`/`Max`；
- **AABB 树**：对 `model.Meshes.Select(m => m.Bounds)` 构建，实现 `IAabbTreeQuery` 的 `struct` 后用 `tree.Traverse(ref query)` 做高性能碰撞/拾取查询。

---

## 文件 I/O 与三维格式（Ara3D.SDK.IO，Windows）

| 场景 | API 示例 |
|------|----------|
| 读取 PLY 网格 | `PlyImporter.LoadMesh(path)` |
| 写出 PLY | `mesh.WritePly(path)` |
| 导出 glTF/GLB | `model.WriteGlb(path)`（`GltfExporter`） |
| 导入 glTF | `ModelRoot.Load(path)`（`Ara3D.IO.SharpGLTF`） |
| BFAST/G3D | `Ara3D.IO.BFAST` / `Ara3D.IO.G3D`（数组序列化与几何交换） |
| STEP 解析 | `Ara3D.IO.StepParser`（ISO STEP 分词/解析） |
| VIM / GeoJSON | `Ara3D.IO.VIM` / `Ara3D.IO.GeoJson`（含 IMDF 室内地图） |

典型「格式转换器」流程：读 IFC/STEP/PLY → 变换/轻量化 → 写 glTF/GLB。

---

## BIM 与 IFC 数据处理（BimOpenSchema）

**BIM 开放模式（BOS）** 把 IFC/Revit 数据规约为列式 **EAV**（Entity-Attribute-Value）结构，便于查询与分析：

- **对象模型**：`IBimData` 聚合 `entities`（`EntityIndex`）、`geometry`（`BimGeometry`）、参数（`Parameters`）、关系（`EntityRelation` + `RelationType`：`ContainedIn`/`Contains`/`HostedBy`/`Hosts`/`BoundedBy`/`AssignedTo`/`GroupedBy`/`AggregatedInto`/`ConnectedTo`/`FillsVoid`/`VoidsElement`/`TypeOf`/`HasType` 等）；
- **IFC 导入**：`IfcToBosConverter.Convert()`（底层经 `Ara3D.IfcLoader` + 原生 web-ifc）把 IFC 转为 BOS；
- **落地导出**：`ParquetUtils`（Parquet）、`DuckDbUtils`（DuckDB）、`ExcelUtils`（`.xlsx`）、`DataTableExportUtils`，可直接进数据湖/分析引擎。

> 用途：把 Revit/IFC 模型导出为 BOS（Parquet）进 DuckDB/数据湖做批量分析与质检。

---

## 典型工作流：PLY 网格 → 变换 → PLY/GLB 双出口

输入一份现成的 PLY 网格，规整坐标后同时产出「可回灌建模工具链的 PLY」与「可进 Web 渲染器的 GLB」，写盘前做一次几何体检。整条链路只在 Windows + `net8.0-windows` 下成立。

**步骤 1：建项目、装包**

```bash
dotnet new console -n MeshPipeline
cd MeshPipeline
dotnet add package Ara3D.SDK.Geometry
dotnet add package Ara3D.IO.PLY
```

```xml
<PropertyGroup>
  <TargetFramework>net8.0-windows</TargetFramework>
  <AllowUnsafeBlocks>true</AllowUnsafeBlocks>
</PropertyGroup>
```

缺 `AllowUnsafeBlocks` 时 `Ara3D.F8` 与 `Ara3D.Memory` 在编译期即失败。

**步骤 2：读入并体检**

```csharp
using Ara3D.Geometry;
using Ara3D.IO.PLY;

TriangleMesh3D mesh = PlyImporter.LoadMesh("input/scan.ply");

Console.WriteLine($"points={mesh.Points.Count} faces={mesh.Triangles.Count}");
Console.WriteLine($"bounds={mesh.Bounds.Min} .. {mesh.Bounds.Max}");
```

坐标跑到 `1e6` 量级通常意味着源数据用了工程本地坐标系，需要在下一步平移到原点附近。

**步骤 3：不可变变换**

```csharp
// 所有变换都返回新网格，绝不原地修改
TriangleMesh3D normalized = mesh
    .Translate(new Vector3(-mesh.Bounds.Min.X, -mesh.Bounds.Min.Y, -mesh.Bounds.Min.Z))
    .Scale(0.001);   // 例如毫米 → 米

Console.WriteLine($"after: {normalized.Points.Count} points");
```

**步骤 4：写出 PLY 与 GLB**

```csharp
using Ara3D.Models;   // Model3D / Material

normalized.WritePly("out/scan-normalized.ply");   // TriangleMesh3D 扩展方法

var model = Model3D.Create(normalized, Material.Default);   // 网格包装成场景模型
model.WriteGlb("out/scan-normalized.glb");                  // IModel3D 扩展方法
```

`Model3D` 有来自 `TriangleMesh3D` 的隐式转换，单网格场景可把网格直接交给需要模型的 API。

**步骤 5：验收**

- `out/` 下两个文件都存在且非空；
- 重新 `PlyImporter.LoadMesh` 读回 PLY，点数与步骤 3 打印一致；
- GLB 在 Three.js / CesiumJS / Blender 中正常显示，模型不再偏移到远处。

### 其他常见链路

- **BIM 数据平台**：IFC/Revit 经 `Ara3D.BimOpenSchema` 转成 BOS 列式结构（EAV），再用其 IO 层落 Parquet/Excel 进 DuckDB 分析；具体类名以仓库 `examples/`、`docs/` 为准。
- **Studio 插件**：实现 `IGenerator`/`IModifier`，把参数化造型或批量修改挂成 Studio 节点。
- **自定义查看器 / Revit 加载项**：`RenderModelData` 产出 GPU 就绪缓冲区接自研渲染器；Revit 侧用 Bowerbird 实时脚本或 BOS 导出插件。

---

## 常见问题（FAQ）

| 问题 | 解答 |
|------|------|
| `AllowUnsafeBlocks` 报错 | `F8`/`Memory`/`StepParser` 使用 `unsafe` 指针，须在 `.csproj` 打开 `<AllowUnsafeBlocks>true</AllowUnsafeBlocks>` |
| 找不到 `web-ifc-library.dll` | 使用 `Ara3D.IfcLoader` 时确保原生 DLL 复制到输出目录，且平台为 **x64 Windows**（勿用 AnyCPU 32 位） |
| `net8.0` 引用了 Windows 专属包报 TFM 不兼容 | 把 `TargetFramework` 改为 `net8.0-windows` |
| 版本冲突 / API 不匹配 | 确保所有 Ara3D 包版本一致（同为 `1.6.2`） |
| Linux/macOS 想用 IFC/PLY | 这些是 `net8.0-windows` 目标，无法在非 Windows 直接运行；可仅用 `Ara3D.SDK.Geometry` 的跨平台能力 |
| 与 Xbim / OCCT 有何区别 | Xbim 专注 .NET BIM/IFC；OCCT 是 C++ 几何内核。Ara3D-SDK 强调**高性能海量三维数据处理 + SIMD + BOS + Studio 插件**的一体化 .NET 方案 |

---

## AI 使用建议

- **推荐场景**：用户需要 **.NET/C# 处理三维网格、BIM/IFC 数据、格式转换（IFC/STEP/PLY↔glTF/GLB/VIM）、或开发 Ara 3D Studio 插件**时加载本技能；纯 Web 3DGS 编辑请改用 [supersplat](../supersplat/SKILL.md)。
- **TFM 选择**：只做几何/跨平台 → `Ara3D.SDK.Geometry`（`net8.0`）；需要文件 I/O、IFC、WPF → `Ara3D.SDK`/`Ara3D.SDK.IO`（`net8.0-windows`，仅 Windows x64）。
- **必开 `AllowUnsafeBlocks`**：`F8`/`Memory`/`StepParser` 使用 `unsafe` 指针，`.csproj` 须设 `<AllowUnsafeBlocks>true</AllowUnsafeBlocks>`。
- **版本一致**：所有 Ara3D 包共享同一版本号（当前 `1.6.2`），生成代码时不要混用不同版本。
- **不可变几何**：`Scale`/`Rotate`/`Translate`/`Deform` 都返回新对象，务必接收返回值（`var m2 = m.Scale(...)`），不要期望原地修改。
- **谨慎编造 API**：SDK 活跃迭代，若不确定签名，建议先反射或查源码/NuGet 包，避免臆造类名与方法。

---

## 相关技能

- **supersplat** — Web 端 3D 高斯泼溅编辑（与网格管线互为补充的表示方式）：[../supersplat/SKILL.md](../supersplat/SKILL.md)
- **elements** — Hypar Elements（同属 .NET/BIM 编程生成方向）：[../elements/SKILL.md](../elements/SKILL.md)
- **xbim** — .NET BIM / IFC 读写与几何：[../../cad/xbim/SKILL.md](../../cad/xbim/SKILL.md)
- **occt** — C++ 几何内核（Ara3D 之外的底层选择）：[../../cad/occt/SKILL.md](../../cad/occt/SKILL.md)
- **cadquery** — Python 参数化建模（跨语言对照）：[../../cad/cadquery/SKILL.md](../../cad/cadquery/SKILL.md)

## 参考资源

- **GitHub 仓库：** <https://github.com/ara3d/ara3d-sdk>（`docs/` 含工作流、包依赖图、发布流程；`examples/Workshop` 为入门课程）
- **NuGet：** <https://www.nuget.org/packages/Ara3D.SDK>
- **Ara 3D 官网：** <https://ara3d.com>
- **上游中文教程：** <https://znlgis.github.io/3d/ara3d-sdk/>（10 章系统教程）
