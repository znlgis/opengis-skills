# polly — API 参考

> 本文是 [../SKILL.md](../SKILL.md) 的补充参考：收录完整的类型、参数、命令与示例。先读 SKILL.md 的高频用法，需要细节时再按小节查本文。

## Contents

- 核心 API 速查

---

## 核心 API 速查

| 策略 | 构建方法 | 关键选项 |
|------|---------|---------|
| 重试 | `AddRetry(new RetryStrategyOptions { ... })` | `MaxRetryAttempts`、`Delay`、`BackoffType`、`UseJitter`、`ShouldHandle` |
| 超时 | `AddTimeout(TimeSpan)` / `AddTimeout(new TimeoutStrategyOptions)` | `TimeoutGenerator`、`OnTimeout` |
| 熔断 | `AddCircuitBreaker(new CircuitBreakerStrategyOptions { ... })` | `FailureRatio`、`MinimumThroughput`、`SamplingDuration`、`BreakDuration` |
| 限流 | `AddRateLimiter(new RateLimiterStrategyOptions { ... })` | 需 `Polly.RateLimiting` 包；`DefaultRateLimiterOptions`、`OnRejected` |
| 对冲 | `AddHedging(new HedgingStrategyOptions<T> { ... })` | `MaxHedgedAttempts`、`Delay`、`ActionGenerator` |
| 降级 | `AddFallback(new FallbackStrategyOptions<T> { ... })` | `ShouldHandle`、`FallbackAction` |
| 管道执行 | `Execute` / `ExecuteAsync` | 委托接收 `CancellationToken` |

### 重试：指数退避 + 抖动

```csharp
using Polly;
using Polly.Retry;

var pipeline = new ResiliencePipelineBuilder()
    .AddRetry(new RetryStrategyOptions
    {
        ShouldHandle = new PredicateBuilder()
            .Handle<HttpRequestException>()
            .Handle<TimeoutRejectedException>(),
        MaxRetryAttempts = 4,
        BackoffType = DelayBackoffType.Exponential,
        UseJitter = true,                    // 避免重试风暴同步
        Delay = TimeSpan.FromSeconds(1),
        OnRetry = args =>
        {
            Console.WriteLine($"retry #{args.AttemptNumber} after {args.RetryDelay}");
            return default;
        }
    })
    .Build();

await pipeline.ExecuteAsync(async token => await httpClient.GetAsync("https://api.example.com/health", token), ct);
```

`MaxRetryAttempts = 4` 表示**额外重试 4 次**（总共最多 5 次调用），这是最常见的 off-by-one 误解。

### 超时：必须传 CancellationToken

```csharp
var pipeline = new ResiliencePipelineBuilder()
    .AddTimeout(new TimeoutStrategyOptions
    {
        Timeout = TimeSpan.FromSeconds(3),
        OnTimeout = args =>
        {
            Console.WriteLine($"{args.Context.OperationKey} timed out after {args.Timeout}");
            return default;
        }
    })
    .Build();

// 委托必须接收并使用 token，否则超时无法中断底层调用
await pipeline.ExecuteAsync(async token => await db.QueryAsync(sql, token), ct);
```

超时策略靠协作式取消生效：委托里不把 token 传给下游，`AddTimeout` 到点只会抛出 `TimeoutRejectedException`，而不会真正终止正在跑的 IO。

### 熔断：失败率触发

```csharp
using Polly.CircuitBreaker;

var pipeline = new ResiliencePipelineBuilder()
    .AddRetry(new RetryStrategyOptions { MaxRetryAttempts = 2 })
    .AddCircuitBreaker(new CircuitBreakerStrategyOptions
    {
        FailureRatio = 0.5,
        MinimumThroughput = 10,
        SamplingDuration = TimeSpan.FromSeconds(30),
        BreakDuration = TimeSpan.FromSeconds(15),
        ShouldHandle = new PredicateBuilder().Handle<HttpRequestException>(),
        OnOpened = args =>
        {
            Console.WriteLine($"circuit opened for {args.BreakDuration}");
            return default;
        }
    })
    .Build();
```

熔断器统计的是"最近 `SamplingDuration` 内至少 `MinimumThroughput` 次调用"的失败比例；熔断打开期间所有执行被快速拒绝，抛 `ExecutionRejectedException` 的派生异常，不再打下游。注意 `BrokenCircuitException` 只存在于 v7 的 `Polly` 包，`Polly.Core`（v8）里没有这个类型。

### 限流

```csharp
// 需额外安装 Polly.RateLimiting，它不在 Polly.Core 中
using Polly.RateLimiting;

var pipeline = new ResiliencePipelineBuilder()
    .AddRateLimiter(new RateLimiterStrategyOptions
    {
        DefaultRateLimiterOptions = new ConcurrencyLimiterOptions
        {
            PermitLimit = 20,
            QueueLimit = 100,
            QueueProcessingOrder = QueueProcessingOrder.OldestFirst
        }
    })
    .Build();
```

### 在 DI 中注册命名管道

异常型重试用非泛型 builder；**结果型重试（按 HTTP 状态码判断）必须用泛型 builder**，取管道时也要带泛型，否则编译不过。

```csharp
// 1) 异常型管道：非泛型 builder
builder.Services.AddResiliencePipeline("orders-api", (pipelineBuilder, context) =>
{
    pipelineBuilder
        .AddRetry(new RetryStrategyOptions { MaxRetryAttempts = 3, Delay = TimeSpan.FromMilliseconds(300) })
        .AddTimeout(TimeSpan.FromSeconds(10));
});

public class OrderClient(ResiliencePipelineProvider<string> pipelines)
{
    public Task<string> GetAsync(CancellationToken ct)
    {
        var pipeline = pipelines.GetPipeline("orders-api");
        return pipeline.ExecuteAsync(async token => await Fetch(token), ct).AsTask();
    }
}

// 2) 结果型管道：泛型注册 + 泛型取回
builder.Services.AddResiliencePipeline<string, HttpResponseMessage>("inventory-api",
    pipelineBuilder =>
    {
        pipelineBuilder.AddRetry(new RetryStrategyOptions<HttpResponseMessage>
        {
            ShouldHandle = new PredicateBuilder<HttpResponseMessage>()
                .HandleResult(r => (int)r.StatusCode >= 500),
            MaxRetryAttempts = 2,
            Delay = TimeSpan.FromMilliseconds(300)
        });
    });

public class InventoryClient(
    HttpClient http,
    ResiliencePipelineProvider<string> pipelines)
{
    public Task<HttpResponseMessage> GetAsync(CancellationToken ct)
    {
        var pipeline = pipelines.GetPipeline<HttpResponseMessage>("inventory-api");
        return pipeline.ExecuteAsync(
            async token => await http.GetAsync("/inventory", token), ct).AsTask();
    }
}
```

### HttpClient 标准弹性

```csharp
builder.Services.AddHttpClient("inventory")
    .AddStandardResilienceHandler();   // 重试 + 熔断 + 总超时 + 尝试超时，内置合理默认值

// 需要覆盖默认值时
builder.Services.AddHttpClient("inventory")
    .AddStandardResilienceHandler(options =>
    {
        options.Retry.MaxRetryAttempts = 3;
        options.AttemptTimeout.Timeout = TimeSpan.FromSeconds(5);
        options.TotalRequestTimeout.Timeout = TimeSpan.FromSeconds(20);
    });
```

`AddStandardResilienceHandler` 来自 `Microsoft.Extensions.Http.Resilience`，与 `Polly.Core` 的管道是同一套引擎，只是把 HTTP 场景的默认参数和指标埋点打好了。

---

