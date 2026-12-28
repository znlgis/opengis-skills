---
name: furion
description: "Use when building .NET Web API apps with minimal boilerplate — IDynamicApiController dynamic controllers, ITransient/IScoped/ISingleton auto DI, JWT, Swagger. Also for endpoints missing from Swagger, DI not resolving because the marker interface is missing, and App not initialized. Furion: convention-over-configuration .NET web framework."
license: MIT
metadata:
  category: csharp
  tags: "dotnet, webapi, framework, dynamic-api, jwt, swagger, dependency-injection"
---

> **项目地址：** <https://gitee.com/dotnetchina/Furion>
>
> **GitHub 镜像：** <https://github.com/MonkSoul/Furion>
>
> **官方文档：** <https://furion.net/>
>
> **NuGet：** `Furion`、`Furion.Pure`
>
> **最新版本：** `Furion` 4.9.9.101（截至 2026-12，[NuGet 实测](https://www.nuget.org/packages/Furion)）/ `Furion.Pure` 4.9.9.10（[NuGet 实测](https://www.nuget.org/packages/Furion)、[官网更新日志](https://furion.net/docs/upgrade/)；`5.0.0-preview.*` 为预览线，未转正）
>
> **许可证：** MIT + Apache-2.0

## 概述

Furion 主要特性：

- **零配置启动**：`Inject()` + `AddInject()` 自动激活
- **动态 API**：实现 `IDynamicApiController` → 自动暴露 RESTful 接口
- **规范化结果**：统一 `RESTfulResult<T>` 响应
- **依赖注入**：`ITransient/IScoped/ISingleton` 标记接口自动注册
- **数据库**：内置 SqlSugar 与 EF Core 双方案
- **鉴权**：`[Authorize]` + JWT + 策略
- **远程请求**：`IHttpRemote` + `[HttpRequest]` 配置式
- **定时任务**：`Furion.Schedule`（基于 Quartz 类似的语法）
- **事件总线**：本地 + RabbitMQ
- **配置**：`App.GetConfig`、`Config<TOptions>`

> Furion 适合 Admin.NET、企业内部系统、微服务后端。

---

## 安装

### 方式一：dotnet CLI

```bash
dotnet add package Furion
# 或基础版（不含全部子包）
dotnet add package Furion.Pure
```

### 方式二：PackageReference

```xml
<ItemGroup>
  <PackageReference Include="Furion" Version="4.9.9.101" />
</ItemGroup>
```

### 方式三：包管理器控制台

```powershell
Install-Package Furion -Version 4.9.9.101
```

### 验证安装

```bash
dotnet list package | grep -i furion
```

包引用成功后，`builder.Inject()` 能编译通过即接入完成。

---

## 启动配置

```csharp
// Program.cs
var builder = WebApplication.CreateBuilder(args).Inject();   // 关键

builder.Services.AddControllers().AddInject();               // 关键

var app = builder.Build();
app.UseInject();                                             // 关键
app.MapControllers();
app.Run();
```

`Inject()` 会扫描程序集自动加载 Furion 的「应用启动模块」（`AppStartup`）。

---

## 动态 API

```csharp
public class HelloService : IDynamicApiController
{
    public string Get() => "Hello Furion";
    public int Add(int a, int b) => a + b;
    public Task<List<User>> List() => /* ... */;
}
```

启动后自动暴露：

- `GET  /api/hello/get`
- `POST /api/hello/add`
- `GET  /api/hello/list`

可用 `[ApiDescriptionSettings]`、`[HttpGet]` 等控制路由。

---

## 规范化响应

默认所有接口返回：

```json
{
  "statusCode": 200,
  "succeeded": true,
  "data": { ... },
  "errors": null,
  "extras": null,
  "timestamp": 1700000000
}
```

异常自动包装为：

```json
{ "statusCode": 500, "succeeded": false, "errors": "ex.Message" }
```

可通过 `App.Configuration["SpecificationDocumentSettings:..."]` 关闭或自定义。

---

## 依赖注入

```csharp
public interface IUserService { User GetById(int id); }

public class UserService : IUserService, ITransient
{
    public User GetById(int id) => /* ... */;
}

// 直接构造函数注入即可，无需 services.AddTransient<...>()
public class HelloService(IUserService userSvc) : IDynamicApiController { ... }
```

`ITransient` / `IScoped` / `ISingleton` 三选一作为标记接口。

---

## 数据库（SqlSugar 集成）

```bash
# 扩展包单独编号（与主包 4.9.9.x 不同号属正常）
dotnet add package Furion.Extras.DatabaseAccessor.SqlSugar --version 4.9.9.11
```

```json
{
  "DbConnectionString": "server=.;database=demo;uid=sa;pwd=...;TrustServerCertificate=true"
}
```

```csharp
builder.Services.AddSqlSugar(new ConnectionConfig {
    ConnectionString = App.Configuration["DbConnectionString"],
    DbType = DbType.SqlServer,
    IsAutoCloseConnection = true
});

public class UserService(ISqlSugarClient db) : IDynamicApiController
{
    public List<User> List() => db.Queryable<User>().ToList();
}
```

EF Core 走 `Furion.DatabaseAccessor`：

```csharp
public class MyDbContext : AppDbContext<MyDbContext> { ... }

builder.Services.AddDatabaseAccessor(opt => {
    opt.AddDbPool<MyDbContext>(DbProvider.SqlServer);
}, "Furion.Database.Migrations");
```

---

## JWT 鉴权

```json
"JWTSettings": {
  "ValidateIssuer": true,
  "ValidateAudience": true,
  "ValidateLifetime": true,
  "ValidIssuer": "Furion",
  "ValidAudience": "Furion",
  "IssuerSigningKey": "Wts3hE2mp..."
}
```

```csharp
builder.Services.AddJwt<JwtHandler>();   // 自定义 IAuthorizationHandler
```

```csharp
[Authorize]
public class OrderService : IDynamicApiController { ... }
```

登录返回：

```csharp
var token = JWTEncryption.Encrypt(new Dictionary<string, object> {
    { "UserId", 1 }, { "Account", "admin" }
});
```

---

## 远程请求（IHttpRemote）

```csharp
public interface IGithub : IHttpDispatchProxy
{
    [Get("https://api.github.com/users/{user}")]
    Task<GithubUser> GetUserAsync([Path] string user);
}

builder.Services.AddRemoteRequest(opt => opt.AddHttpProxy<IGithub>());

// 注入即用
public class HelloService(IGithub gh) : IDynamicApiController
{
    public Task<GithubUser> User(string user) => gh.GetUserAsync(user);
}
```

---

## 定时任务（Furion.Schedule）

```csharp
[JobDetail("job1", Description = "每分钟一次")]
[PeriodSeconds(60, TriggerId = "trigger1")]
public class HelloJob : IJob
{
    public Task ExecuteAsync(JobExecutingContext context, CancellationToken ct)
        => Console.Out.WriteLineAsync("hello " + DateTime.Now);
}

builder.Services.AddSchedule(opt => opt.AddJob<HelloJob>());
```

---

## 事件总线

```csharp
public class OrderCreatedEventSubscriber : IEventSubscriber
{
    [EventSubscribe("order:created")]
    public Task OnOrderCreated(EventHandlerExecutingContext ctx)
    {
        var order = ctx.Source.Payload as Order;
        return Task.CompletedTask;
    }
}

builder.Services.AddEventBus(opt =>
    opt.AddSubscriber<OrderCreatedEventSubscriber>());

// 触发
await eventPublisher.PublishAsync("order:created", new Order { Id = 1 });
```

---

## 配置访问

```csharp
var dbCs = App.Configuration["DbConnectionString"];

[Configuration]
public class JwtSettings { public string ValidIssuer { get; set; } = ""; }

var jwt = App.GetConfig<JwtSettings>("JWTSettings");
```

---

## 典型工作流

### 工作流一：从空项目到可调用的 API

1. `dotnet new webapi` 建项目，引入 `Furion` 包
2. 入口三步：`builder.Inject()` → `builder.Services.AddControllers().AddInject()` → `app.UseInject()`
3. 写服务：实现 `IDynamicApiController`，配 `ITransient`/`IScoped`/`ISingleton` 之一，接口自动按方法名映射成 HTTP 端点
4. 打开 Swagger 核对分组与动词，命名不匹配的用 `[HttpPost]` 等特性覆盖
5. 需要鉴权时接入 `JWTSettings` + `AddJwt<JwtHandler>()` + `[Authorize]`

### 工作流二：加数据库与定时任务

1. 选 ORM：SqlSugar（`AddSqlSugar`）或 EF Core（`AddDatabaseAccessor`）
2. 定时任务实现 `IJob`，远程调用用 `IHttpDispatchProxy`，跨模块解耦用 `IEventSubscriber`
3. 配置从 `appsettings.json` 经 Furion 配置体系读取，不直接 `Configuration["..."]` 硬编码

### 工作流三：规范化响应与异常处理

1. 默认所有接口包装成 `{statusCode, succeeded, data, errors}`，前端统一按此解析
2. 需要裸返回时通过配置关闭规范化
3. 业务异常抛 Furion 的友好异常类型，由框架统一转成响应

---

## 常见问题

| 报错 / 现象 | 原因 → 处置 |
|------|------|
| 接口未暴露（404） | 服务未实现 `IDynamicApiController`，或只调了 `AddInject()` 没调 `app.UseInject()`；两处都补上 |
| Swagger 不显示 | 启用 `app.UseInject()`；检查 `SpecificationDocumentSettings.GroupOpenApiInfos` 是否把该分组过滤掉 |
| DI 不生效（`InvalidOperationException: Unable to resolve service for type ...`） | 实现类需带 `ITransient/IScoped/ISingleton` 之一；抽象类不会被扫描 |
| 注入 `IHttpDispatchProxy` 接口报未注册 | 只声明了接口没注册：`builder.Services.AddRemoteRequest(o => o.AddHttpProxy<IGithub>())` |
| 定时任务不触发 | 实现了 `IJob` 但没 `AddSchedule(o => o.AddJob<HelloJob>())`；确认 `[JobDetail]`/`[PeriodSeconds]` 同时存在 |
| `App` 未初始化（`NullReferenceException`） | 在 `builder.Inject()` 之前访问 `App.Configuration`/`App.GetConfig`；移到构建 `builder` 之后再读 |
| `App.GetConfig<T>("Section")` 返回 null | `appsettings.json` 里节名大小写不匹配，或该文件的 `CopyToOutputDirectory` 没设；核对节名并确认配置随输出目录发布 |
| 单元测试里 `App` 不可用 | 用 `Furion.UnitTesting` 包，或在测试启动时调用 `App.Initialize()` |

---

## AI 使用建议

### 推荐工作流

1. **快速起步**：`dotnet new webapi` → 添加 Furion 包 → `builder.Services.AddControllers().AddInject()` → `app.UseInject()`
2. **定义服务**：实现 `IDynamicApiController` + 标记接口（`ITransient`/`IScoped`/`ISingleton`）→ 接口自动暴露
3. **配置数据库**：二选一 — SqlSugar（`AddSqlSugar`）或 EF Core（`AddDatabaseAccessor`）
4. **鉴权**：配置 `JWTSettings` + `AddJwt<JwtHandler>()` + `[Authorize]`
5. **扩展**：远程请求用 `IHttpDispatchProxy`，定时任务用 `IJob`，事件总线用 `IEventSubscriber`

### 关键模式与常见陷阱

- **`Inject()` 三步走**：`builder.Inject()` → `builder.Services.AddControllers().AddInject()` → `app.UseInject()`，缺一不可
- **动态 API 命名**：方法名决定 HTTP 动词（`Get`/`Post`/`Add`/`Update`/`Delete`/`Page`），不匹配时用 `[HttpPost]` 覆盖
- **DI 标记接口**：`ITransient`/`IScoped`/`ISingleton` 三选一，Abstract 类不生效
- **规范化响应**：所有接口默认包装为 `{statusCode, succeeded, data, errors}`，可通过配置关闭
- **Swagger 不显示**：检查 `app.UseInject()` 是否正确调用，以及 `SpecificationDocumentSettings` 分组配置

### 如何选择正确方案

| 场景 | 推荐方案 |
|------|---------|
| 快速构建单体 API | Furion 动态 API |
| 已有大型项目渐进迁移 | 仅用 Furion 的 DI/配置/事件总线 |
| 微服务架构 | Furion + 自建网关 |
| 前后端分离后台 | Furion（后端）+ Admin.NET 前端模板 |

---

## 相关技能

- **sqlsugar** — Furion 默认推荐的 ORM，提供链式查询与多数据库支持：[../sqlsugar/SKILL.md](../sqlsugar/SKILL.md)
- **admin-net-backend** — 基于 Furion + SqlSugar 的完整后台框架，适合直接生成项目：[../admin-net-backend/SKILL.md](../admin-net-backend/SKILL.md)
- **serilog** — 结构化日志，替换或补充 Furion 内置日志输出：[../serilog/SKILL.md](../serilog/SKILL.md)
- **polly** — 弹性策略，配合 `IHttpRemote` 处理远程调用故障：[../polly/SKILL.md](../polly/SKILL.md)

---

## 参考资源

- 官网：<https://furion.net/>
- 仓库：<https://gitee.com/dotnetchina/Furion>
- 中文教程（znlgis）：<https://znlgis.github.io/csharp/Furion/>
