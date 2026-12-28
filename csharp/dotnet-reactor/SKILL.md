---
name: dotnet-reactor
description: "Use when protecting .NET assemblies from reverse engineering or adding license enforcement — Necrobit IL encryption, obfuscation, string encryption, control-flow obfuscation, anti-debug/anti-tamper, License Manager serials, dotNET_Reactor.Console CI runs, merge assemblies. Also for Type.GetType failures after obfuscation, broken XAML bindings and JSON deserialization, and antivirus false positives. .NET Reactor: commercial .NET protection."
license: MIT
metadata:
  category: csharp
  tags: "dotnet, obfuscation, protection, licensing, security, eziriz, code-protection"
---

> **产品定位：** 商业闭源 .NET 代码保护与授权工具（Eziriz 出品；非开源项目，无公开仓库）
>
> **项目主页：** <https://www.eziriz.com/>（Eziriz 商业产品官网）
>
> **官网：** <https://www.eziriz.com/dotnet_reactor.htm>
>
> **下载：** <https://www.eziriz.com/downloads.htm>
>
> **最新版本：** 7.7.5.0（Release date 2026-12-17；商业闭源、不在 NuGet 分发；截至 2026-12 实测，[官网下载页](https://www.eziriz.com/downloads.htm)、[版本历史](https://www.eziriz.com/reactor_history.htm)）。7.7.5.0 新增混合主密钥（RSA-3072 + ML-DSA-87 后量子签名）、强化 Anti Tampering 并修复合并 satellite DLL 的问题；使用 LicenseGen 签发授权时需同步升级 LicenseGenerator NuGet 包，旧主密钥不会自动更换
>
> **许可证：** 商业（提供个人/企业/全球许可证）

> **说明：** 本 SKILL 仅作为技术使用说明，请确保使用 .NET Reactor 时拥有合法授权，并仅对自己拥有版权的代码使用。

## 概述

.NET Reactor 主要功能：

- **代码加密**：将 IL 编译为本机受保护代码（Necrobit）
- **代码虚拟化**：7.7 起提供带 **AOT 支持**的 Code Virtualization Engine，把关键方法编译为虚拟指令解释执行
- **完整性保护**：7.7 新增 Integrity Virtualization，Anti Tampering 不再只是签名/Hash 校验
- **混淆**：方法名/类名/字段名重命名、控制流模糊、跨程序集混淆（7.7 起支持合并程序集与 ReadyToRun）
- **字符串加密**：常量字符串运行时解密（7.7 起运行时开销降低约 40%）
- **资源加密 / 压缩**
- **反调试 / 反篡改 / Anti-ILdasm**
- **许可证系统**：序列号 / 硬件绑定 / 试用期 / 黑名单；7.7 起签发密钥默认升级为 **RSA 3072**
- **合并程序集**：将依赖 dll 合并入主可执行文件
- **支持目标**：.NET Framework、.NET Core / .NET 5.0-11.0、ASP.NET Core，以及 Xamarin、Unity、Blazor 程序集（以官网支持列表为准）

---

## 安装与启动

.NET Reactor 是商业闭源 Windows 桌面工具，不走 NuGet，安装方式只有下面两种：

### 方式一：官网安装包（推荐）

1. 打开 <https://www.eziriz.com/downloads.htm>，下载 .NET Reactor 7.7.5.0（Demo 版可先试用）
2. 安装后启动，输入购买的 License 完成激活
3. 主界面：左侧选项卡（Files / Protection / Native EXE File / License Manager / ...）

### 方式二：命令行工具单独分发（CI 用）

把安装目录下的 `dotNET_Reactor.Console.exe` 及其依赖复制到构建机，用 `.nrproj` 配置文件驱动，无需 GUI。

```bash
# 验证安装：控制台工具能启动并打印用法
# 安装路径因版本与安装选项而异，先在安装目录里定位到 dotNET_Reactor.Console.exe
"<安装目录>/dotNET_Reactor.Console.exe"
```

> Linux 构建机无法跑 GUI：官方 Control 控制台只随 Windows 安装包分发，跨平台流水线请把保护步骤放到 Windows runner 上（或在 Linux 上通过 Wine 运行，但不属于官方支持路径）。

也支持命令行 `dotNET_Reactor.Console.exe` 与 MSBuild 集成（CI 友好）。

---

## 基本保护流程（GUI）

1. **Files** → Add Files：添加要保护的 .exe / .dll
2. **Protection** 选项卡：
   - **Necrobit Protection**（IL 加密，推荐必开）
   - **Anti ILDASM**
   - **Anti Tampering** / **Integrity Virtualization**（7.7 新增，更强的完整性校验）
   - **Obfuscation** → 重命名
   - **Control Flow Obfuscation**
   - **Code Virtualization**（7.7 新增引擎，支持 AOT；只对热点/关键方法开启，解释执行有性能成本）
   - **String Encryption**
   - **Resource Encryption / Compression**（按需）
   - **Anti Debug**
3. **Native EXE File**（可选）：将 EXE 编译为原生壳
4. **Output Path**：输出目录
5. 点击 **Protect**

完成后建议：

- 将原 dll/exe 备份
- 仅分发保护后的版本
- 测试运行（保护可能影响反射、序列化、IL 注入框架）

---

## 命令行（CI / 构建集成）

```bash
dotNET_Reactor.Console -project myproj.nrproj
# 或直接传参
dotNET_Reactor.Console -file App.dll \
                      -targetfile Protected\App.dll \
                      -necrobit 1 -obfuscation 1 -control_flow_obfuscation 1 \
                      -string_encryption 1 -anti_ildasm 1 -anti_tampering 1
```

`-project` 即保存的 GUI 配置（.nrproj XML）。

### MSBuild 集成

```xml
<Target Name="Protect" AfterTargets="Build">
  <Exec Command="dotNET_Reactor.Console -project $(MSBuildThisFileDirectory)protect.nrproj"/>
</Target>
```

---

## 排除规则（不重命名公开 API）

通过 GUI **Obfuscation** 选项卡或属性：

```csharp
[Obfuscation(Exclude = true, ApplyToMembers = true)]
public class PublicApi
{
    public string Hello() => "hi";
}
```

或在 `.nrproj` 中手动配置 Exclude 表。

> 推荐排除：

- 公共 API、对外 SDK
- 反射调用的方法 / 类型
- 序列化字段（JSON/XML/Protobuf）
- WPF/WinForms 控件类型（XAML 绑定）
- DI 容器扫描的服务

---

## 许可证 / 软件授权

### 1. 在主程序加入许可校验

在 GUI 的 `License Manager` 页生成 `License Generator + License Library`：生成器会按你的设置产出一个校验类（**类名、命名空间与文件都由生成器决定**，每个项目不同）。把生成的源文件加入项目，在入口调用它的校验方法，失败则显示注册窗口或退出：

```csharp
// 伪代码：类型与方法名以 License Generator 生成的源码为准，不要照抄下面两个名字
if (!GeneratedLicenseClass.IsValid())   // ← 替换为生成类的实际校验入口
{
    // 显示注册窗体或退出
    Application.Exit();
}
```

生成过程中会同时给出该类的排除建议；若类名与属性被重命名，授权校验会在保护后失效，务必按生成器说明把校验类整体排除重命名（`[Obfuscation(Exclude = true, ApplyToMembers = true)]` 或 `.nrproj` 的 Exclude 表）。

### 2. 在 GUI 启用 License Manager

`License Manager` 选项卡 → Enable Licensing → 配置：

- Type：Time-Limited / Hardware-Locked / Single Use
- Public Key：粘贴生成的公钥
- 校验失败动作：退出 / 显示对话框

### 3. 使用 License Generator 生成序列号

- Hardware ID：客户机器唯一码
- Expire Date：到期日
- Custom Data：自定义信息（用户名/邮箱）

---

## 试用版

GUI → License Manager → Trial Settings：

- 试用天数 / 启动次数
- 试用结束动作：禁用功能 / 提示购买 / 退出

---

## 反调试 / 反篡改

GUI → Advanced：

- Anti Debug：检测调试器 → 立即退出
- Anti Tampering：校验程序集签名 / Hash
- VM Detection：检测虚拟机
- Anti ILDASM：标记元数据让 ILDASM 拒绝

---

## 程序集合并

`Files` → Add multi assemblies → `Merge Assemblies`：将依赖打包到主 exe：

- 减少分发文件数
- 一并保护依赖
- 注意：合并后程序集的强签名失效；反射 `Assembly.GetExecutingAssembly().Location` 可能变化

---

## .NET Core / .NET 5+ 注意事项

- 选择对应运行时（CoreCLR）
- NativeAOT 产物是原生机器码、没有可加密的 IL，Necrobit 无从生效；7.7 起可用 **Code Virtualization Engine（带 AOT 支持）** 覆盖 AOT 场景，其余情况仍建议按 JIT/CoreCLR 模式发布，或改用代码签名 + 服务端授权校验
- 7.7 起 ReadyToRun 程序的跨程序集混淆需通过 **Build Integration Manager** 接入，直接放 dll 进 Files 列表不会自动串联
- `dotnet publish -c Release` 后再保护，对 self-contained 多文件目录可批量保护
- 单文件发布：先生成单文件，再保护其外层 EXE 可能受限；建议保护 framework-dependent dll

---

## 与开源混淆器对比

| 工具 | 类型 | 强度 | 注意 |
|------|------|------|------|
| **.NET Reactor** | 商业 | 高（IL 加密 + 控制流） | 收费 |
| ConfuserEx 2 | 开源 | 中 | 维护活跃度低 |
| Obfuscar | 开源 | 仅重命名 | 简单稳定 |
| Eazfuscator.NET | 商业 | 高 | 收费 |

---

## 典型工作流

### 工作流一：首次保护一个发布包

1. 在 GUI 里 Add Files 加入待保护的 .exe / .dll
2. Protection 选项卡逐项勾选：Necrobit（IL 加密）+ Obfuscation + Control Flow + String Encryption + Anti ILDASM/Anti Tampering，按需再加资源加密
3. 用排除规则把反射、序列化、XAML 绑定用到的类型排除掉
4. 设 Output Path 后点 Protect，备份原始程序集，只分发保护后的版本
5. 对保护后的产物跑一遍回归测试（反射、序列化、插件加载最容易被影响）

### 工作流二：接入 CI / MSBuild

1. GUI 里调好参数后保存 `.nrproj`（XML），提交进仓库
2. 构建脚本调用 `dotNET_Reactor.Console -project xxx.nrproj`，或直接传 `-file/-targetfile/-necrobit/-obfuscation/...` 参数
3. MSBuild 用 `AfterTargets="Build"` 的 Exec 任务自动执行
4. 构建完在流水线上跑冒烟测试，确认保护没有破坏启动与授权校验

---

## 常见问题

| 报错 / 现象 | 原因 → 处置 |
|------|------|
| 反射 `Type.GetType("...")` 失败 | 排除被反射的类型/方法 |
| 序列化字段丢失 | JSON 用 `[JsonProperty]` 显式映射；或排除字段 |
| WPF XAML 绑定失败 | 排除被 XAML 引用的类型与属性 |
| 启动慢 | Necrobit 解密成本；可关闭部分保护项 |
| 被 AV 误报 | 联系杀软厂商加白；选择「Anti Debug = Mild」 |
| 升级到 7.7 后旧许可证/序列号校验失效 | 7.7 把主密钥升级为 RSA 3072，签发侧需换用新版 LicenseGenerator NuGet 包重新生成，旧密钥签发的授权不再匹配 |
| 7.7 保护后启动变慢 | Code Virtualization 是解释执行，按方法粒度只对关键方法开启；Necrobit 本身在 7.7 已优化 .NET 8+ 启动性能 |
| Linux / macOS 上运行保护后的程序报错 | 官方宣称 Necrobit 覆盖 Windows / Linux / OS X，但仍与目标 .NET 运行时版本相关：先用 Demo 版对同一构建产物复现，确认失败再退回 Windows 构建 agent 或调整保护项 |
| AOT 发布后再保护，程序行为异常 | 原生 AOT 产物没有 IL 可加密，保护器会跳过或破坏启动；受保护版本改用 `dotnet publish` 的 JIT 模式 |

---

## AI 使用建议

### 推荐工作流

1. **先确定保护目标**：反编译防护 → Necrobit + Obfuscation，授权管理 → License Manager，分发简化 → Merge Assemblies
2. **GUI 先调参**：在 GUI 中逐项测试保护效果，保存 `.nrproj` 配置文件
3. **CI 集成**：将 `.nrproj` 加入仓库，MSBuild AfterTarget 自动保护
4. **排除反射类型**：扫描项目中所有 `Type.GetType()` / `Assembly.Load()` 调用，加入 Exclude 列表
5. **测试验证**：对保护后的程序集跑完整回归测试

### 关键模式与常见陷阱

- **反射失效**：混淆后 `Type.GetType("全名")` 会失败，必须排除被反射的类型
- **序列化字段丢失**：JSON/XML/Protobuf 序列化的属性名改变后反序列化失败，需 `[Obfuscation(Exclude=true)]`
- **WPF XAML 绑定断裂**：XAML 中 `{Binding Path=Name}` 依赖属性名，必须排除被绑定的类型
- **DI 容器扫描失败**：`ITransient`/`IScoped` 接口按名称匹配的服务可能失效
- **强签名失效**：合并程序集后强签名会丢失，需在保护后重新签名
- **AV 误报**：Necrobit 加密壳可能被杀软标记，建议联系厂商加白；可选择 Mild 模式降低误报

### 如何选择正确方案

| 场景 | 推荐方案 |
|------|---------|
| 商业软件防破解 | .NET Reactor（Necrobit + 授权） |
| 开源项目基础混淆 | Obfuscar（免费，仅重命名） |
| 无需混淆（API 已鉴权） | 不保护，靠服务端鉴权 |
| 单文件分发 | Merge Assemblies + 保护 |

---

## 相关技能

- **furion** — .NET Web 框架，dotnet-reactor 可保护 Furion 构建的 API/桌面应用：[../furion/SKILL.md](../furion/SKILL.md)
- **admin-net-backend** — 典型可分发后台项目，保护后需逐项验证动态 API 与反射调用：[../admin-net-backend/SKILL.md](../admin-net-backend/SKILL.md)
- **sentry** — 保护后堆栈需反混淆，配合 Debug Files / Release 还原符号：[../sentry/SKILL.md](../sentry/SKILL.md)
- **serilog** — 保护前后的运行日志，用于确认反射与序列化是否被破坏：[../serilog/SKILL.md](../serilog/SKILL.md)

---

## 参考资源

- 官网与用户手册：<https://www.eziriz.com/dotnet_reactor.htm>
- 中文教程（znlgis）：<https://znlgis.github.io/csharp/dotnet-reactor/>
