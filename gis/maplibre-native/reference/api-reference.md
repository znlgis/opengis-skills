# maplibre-native — API 参考

> 本文是 [../SKILL.md](../SKILL.md) 的补充参考：收录完整的类型、参数、命令与示例。先读 SKILL.md 的高频用法，需要细节时再按小节查本文。

## Contents

- 核心 API

---

## 核心 API

### 平台 API 对照

| 能力 | Android | iOS / macOS | Node.js |
|------|---------|-------------|---------|
| 地图视图 | `MapView` + `getMapAsync` | `MLNMapView` | `mbgl.Map` |
| 初始化 | `MapLibre.getInstance(context)` | 直接创建视图 | `new mbgl.Map(options)` |
| 样式 | `map.setStyle(json or url)` | `styleURL` / `MLNStyle` | `map.load(style)` |
| 相机 | `map.cameraPosition = ...` | `setCenterCoordinate` 等 | `render({center, zoom, bearing, pitch})` |
| 数据源 | `GeoJsonSource` / `VectorSource` | `MLNShapeSource` / `MLNVectorTileSource` | 通过 `request` 回调供给 |
| 出图 | `MapSnapshotter` | `MLNMapSnapshotter` | `map.render(callback)` |
| 生命周期 | `onStart/onResume/onPause/onStop/onDestroy` | UIViewController 生命周期 | `map.release()` |

### 样式与图层

原生端与 maplibre-gl-js 共用 Style Spec，样式 JSON 可以直接复用。运行时改样式的三种方式：

```kotlin
// Android：整体换样式（会重建图层）
map.setStyle("https://demotiles.maplibre.org/style.json")

// 用 builder 构造样式，便于插入自定义字体与图层
val style = Style.Builder()
    .fromUri("https://demotiles.maplibre.org/style.json")
    .withSource(GeoJsonSource("pois", GeoJsonSourceOptions().data(geojson)))
    .withLayer(CircleLayer("pois-layer", "pois"))
map.setStyle(style)
```

```swift
// iOS：通过 MLNStyle 追加 source 与 layer
let source = MLNShapeSource(identifier: "pois", shape: shape, options: nil)
style.addSource(source)
let layer = MLNCircleStyleLayer(identifier: "pois-layer", source: source)
layer.circleRadius = NSExpression(forConstantValue: 6)
style.addLayer(layer)
```

### 相机与交互

```kotlin
import org.maplibre.android.camera.CameraUpdateFactory

map.animateCamera(CameraUpdateFactory.newLatLngZoom(LatLng(39.91, 116.39), 10.0), 1000)
map.cameraPosition = CameraPosition.Builder()
    .target(LatLng(39.91, 116.39))
    .zoom(12.0).tilt(45.0).bearing(30.0)
    .build()
```

```swift
mapView.setCenter(CLLocationCoordinate2D(latitude: 39.91, longitude: 116.39), zoomLevel: 10, animated: true)
mapView.setDirection(30, animated: false)
```

手势（平移、缩放、旋转、倾斜）默认开启；`MapView` 的点击/长按回调在 Android 侧通过 `map.addOnMapClickListener` 等注册，iOS 侧走 `MLNMapViewDelegate`。

### 离线地图与缓存

Android 的 `OfflineManager` / `OfflineRegion` 可把指定 bbox 与缩放范围的瓦片预下载到本地数据库，之后无网仍可渲染。要点：

1. 定义 `OfflineTilePyramidRegionDefinition`（样式 URL + bbox + min/max zoom + 像素比）
2. `OfflineManager.createOfflineRegion` 提交下载任务，监听进度回调
3. 下载受瓦片服务端的 `Cache-Control` 与服务条款约束，公共底图不保证允许批量离线
4. 清理用 `deleteOfflineRegion`，避免移动端存储长期膨胀

### 自定义图层与扩展

C++ 内核支持自定义图层钩子，但各平台暴露程度不同。实际项目更常见的是：

- 用 Style Spec 的 `symbol` / `fill-extrusion` 等原生图层满足需求，避免自写渲染代码
- 标注与交互覆盖物用平台原生控件叠加（Android `SymbolManager`、iOS annotation）
- 需要真正自定义 GPU 绘制时，走 C++ 层并在目标平台重新绑定，成本高，先确认没有样式层解法

---

