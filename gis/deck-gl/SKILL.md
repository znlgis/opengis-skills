---
name: deck-gl
description: "Use when visualizing large geospatial datasets in the browser with deck.gl 10.0.0 — ScatterplotLayer/GeoJsonLayer, HexagonLayer/ScreenGridLayer aggregation, MVTLayer/TileLayer, @deck.gl/mapbox MapboxOverlay over MapLibre, or debugging blank canvases, stale data props and mismatched @deck.gl/* subpackage versions."
license: MIT
metadata:
  category: gis
  tags: "javascript, web, webgl, webgpu, data-visualization, geospatial, map-layers, aggregation, maplibre, mapbox"
---

> **项目地址：** <https://github.com/visgl/deck.gl>
>
> **官方文档：** <https://deck.gl/>
>
> **最新版本：** 10.0.0（截至 2026-12，npm `@deck.gl/core` latest，2026-12-25；[Release v10.0.0](https://github.com/visgl/deck.gl/releases/tag/v10.0.0)）｜ **10.0 升级注意**：需配套 luma.gl v10 / loaders.gl v5 / math.gl v5，默认在支持的浏览器用 WebGPU（否则回退 WebGL2），新增 Arrow/SQL 图层输入与 React 19 兼容；升级前读官方迁移指南
>
> **许可证：** MIT

## 概述

deck.gl 是 vis.gl 项目（OpenJS Foundation 托管）推出的 Web 数据可视化框架，基于 WebGL2/WebGPU（底层 luma.gl）把数据映射为 GPU 图层，再通过视图（view）渲染。它面向大规模数据：百万级点位、海量 GeoJSON 面、矢量瓦片均可交互式渲染，是 WebGIS 前端在数据量超过常规 DOM/SVG 方案时的首选。核心架构是「图层（Layer）+ 视图（View）」组合式设计，并与 MapLibre / Mapbox / Google Maps / ArcGIS 底图集成。

- **GPU 渲染**：数据以属性缓冲上传显存，顶点/片元着色器完成绘制，CPU 只负责一次性数据展开
- **图层目录**：基础图层（Scatterplot、GeoJson、Path、Polygon、Icon、Text）、地理图层（Tile、MVT、Terrain、H3）、聚合图层（Hexagon、Grid、ScreenGrid、Heatmap、Contour）
- **多视图**：`MapView`、`OrthographicView`、`FirstPersonView`、`GlobeView`，一个 `Deck` 实例可同时承载多个视图
- **底图集成**：`@deck.gl/mapbox` 提供 `MapboxOverlay`，支持叠加（overlaid）与交错（interleaved）两种模式
- **交互内置**：GPU 拾取（picking）、悬停/点击回调、tooltip、高亮与过滤

---

## 环境准备

### 安装

按需选择整包或子包：整包 `deck.gl` 含全部子模块且可 tree-shaking；子包体积更小，但**各子包版本需手动保持一致**。

```bash
npm install deck.gl                 # 整包（含全部功能）
npm install @deck.gl/core @deck.gl/layers   # 最小组合：核心 + 基础图层
npm install @deck.gl/core @deck.gl/layers @deck.gl/aggregation-layers @deck.gl/geo-layers @deck.gl/react
npm install @deck.gl/mapbox maplibre-gl     # 与 MapLibre / Mapbox 底图集成
```

| 子包 | 作用 |
|------|------|
| `@deck.gl/core` / `@deck.gl/layers` | `Deck`、视图、控制器、图层基类与基础图层 |
| `@deck.gl/aggregation-layers` / `@deck.gl/geo-layers` | 聚合图层；地理图层（Tile、MVT、Terrain、H3、S2） |
| `@deck.gl/mesh-layers` | 3D 网格与场景图（SimpleMesh、Scene） |
| `@deck.gl/mapbox` / `@deck.gl/maplibre` | Mapbox / MapLibre GL JS 集成入口 |
| `@deck.gl/react` / `@deck.gl/json` | React 封装组件 `DeckGL`；JSON 声明式图层配置 |

### CDN 快速试用

```html
<script src="https://unpkg.com/deck.gl@10.0.0/dist.min.js"></script>
```

### 验证

独立渲染一个 `ScatterplotLayer`，页面出现可拖拽缩放的散点即环境正常。`Deck` 创建的 canvas 是透明覆盖层，独立使用时通常需自行放置底图或设置页面背景。

```javascript
import {Deck} from '@deck.gl/core';
import {ScatterplotLayer} from '@deck.gl/layers';

new Deck({
  initialViewState: {longitude: -122.45, latitude: 37.8, zoom: 11},
  controller: true,
  layers: [
    new ScatterplotLayer({
      data: [{position: [-122.45, 37.8], radius: 100, color: [255, 0, 0]}],
      getPosition: d => d.position,
      getRadius: d => d.radius,
      getFillColor: d => d.color,
      pickable: true
    })
  ],
  getTooltip: ({object}) => object && '命中散点'
});
```

---

## 核心 API

完整内容见 [reference/api-reference.md](reference/api-reference.md)。

## 典型工作流

以「MapLibre 底图 + 百万级点位聚合 + 矢量瓦片底图数据 + 点击查看详情」为例：

1. 安装 `@deck.gl/core`、`@deck.gl/layers`、`@deck.gl/aggregation-layers`、`@deck.gl/geo-layers`、`@deck.gl/mapbox` 与 `maplibre-gl`
2. 初始化 `maplibregl.Map`，在 `load` 事件后创建 `MapboxOverlay`
3. 概览用聚合图层（`HexagonLayer` / `ScreenGridLayer`），细节用 `ScatterplotLayer`
4. 需要矢量瓦片数据时叠加 `MVTLayer`
5. 绑定 `getTooltip` 与 `onClick` 实现悬停与点击反馈
6. 数据刷新时调用 `overlay.setProps({layers: [...]})`，保持 `data` 引用稳定
7. 组件卸载时 `map.removeControl(overlay)`（MapboxOverlay 无公开 `finalize()`，由 onRemove 释放内部 Deck）

```javascript
import {MapboxOverlay} from '@deck.gl/mapbox';
import {HexagonLayer} from '@deck.gl/aggregation-layers';

// map：已初始化并触发过 load 的 maplibregl.Map 实例
const data = await fetch('/api/bike-parking').then(r => r.json());

const overlay = new MapboxOverlay({
  interleaved: true,
  layers: [
    new HexagonLayer({
      id: 'density',
      data,
      getPosition: d => d.coordinates,
      getColorWeight: d => d.count,
      getElevationWeight: d => d.count,
      radius: 200,
      extruded: true,
      elevationScale: 4,
      pickable: true
    })
  ],
  getTooltip: ({object}) => object && `数量：${object.elevationValue ?? object.count}`
});

map.addControl(overlay);
```

---

## 最佳实践

1. **保持 `data` 引用稳定**：图层通过浅比较判断数据是否变化，若每次渲染都用 `.filter()` / `.map()` 生成新数组，会每帧重建 GPU 缓冲；确需比较内容时用 `dataComparator`
2. **访问器尽量用常量**：常量 props 的更新成本远低于函数，能预计算就预计算，避免在访问器里创建新数组
3. **按需开启 `pickable`**：拾取要额外做一次离屏渲染，不需要 tooltip/点击的图层保持默认 `false`；每帧可拾取图层上限约 256 个
4. **用 `visible` 替代增删图层**：移除图层会丢弃已上传的 GPU 状态，重新显示时需重新构建
5. **用 `updateTriggers` 精准失效**：只让依赖某个字段的属性重建，而非整层重建
6. **大数据量走二进制**：提供带 `length` 字段的非迭代对象，或在 `data.attributes` 中直接给出类型化数组，可绕过 CPU 属性展开（仅限非复合图层）
7. **注意 overdraw 与像素比**：片元着色成本随屏幕像素增长，高分屏下可关闭 `useDevicePixels`；单图层数据量上限约 1600 万项
8. **图层数量控制在百级以内**：deck.gl 并非为数千图层设计，图层过多会拖慢拾取与排序
9. **交错模式留意抗锯齿**：底图上下文 `antialias` 为 false，需要时在相关图层上开 `antialiasing: true`；生产环境也不要开启 luma.gl 的 debug 模式

---

## 常见问题

| 问题 | 原因与解决 |
|------|------------|
| 页面空白，无任何图层 | 容器未设置高度或 canvas 被遮挡：为容器设置显式 `height`；独立模式记得 canvas 是透明层，需要背景或底图 |
| 报错 `Cannot read properties of undefined` 或图层不生效 | 子包版本不一致：整包安装，或保证 `@deck.gl/*` 各子包版本号完全一致（子包版本需手动同步） |
| 图层数据更新了但画面不变 | `data` 引用未变化，或访问器依赖的外部变量未触发失效：改用新数组引用，或用 `updateTriggers` 声明依赖 |
| tooltip / 点击无反应 | 图层 `pickable` 为默认的 `false`：显式设为 `true`；点太小可调大 `pickingRadius`，或确认 `layerIds` 过滤条件正确 |
| 交错模式渲染异常或图层被底图遮挡 | 底图非 WebGL2 上下文时 deck 无法插入（WebGL1 不支持）；检查 `beforeId` 是否指向底图存在的图层 id，Mapbox v3 Standard 样式改用 `slot: 'bottom'` |
| Mapbox 底图报 401 / 提示需要 access token | Mapbox GL JS v2+ 需配置 `accessToken`：改用 MapLibre 则无需 token，或正确设置 `mapbox-gl` 的 token |
| 悬停时卡顿、掉帧 | 拾取成本过高：关闭非必要图层的 `pickable`，减少可拾取图层数量，或在高分屏上关闭 `useDevicePixels` |
| 百万级点位渲染慢或内存高 | 未启用 GPU 聚合或访问器过重：改用 `HexagonLayer` / `ScreenGridLayer`（`gpuAggregation: true`），并让访问器保持轻量 |
| 聚合图层颜色全是同一档 | `colorDomain` 未按数据设定：留空让其自动取实际最值，或显式传入 `[min, max]`；权重字段需通过 `getColorWeight` 提供 |

---

## AI 使用建议

- **执行环境**：`npm install`、`npm run build` 在终端中执行；子包多、安装输出长，重定向到文件再分段读。
- **先探测版本**：`npm ls deck.gl @deck.gl/core @deck.gl/layers @deck.gl/geo-layers`；所有 `@deck.gl/*` 必须是同一版本 10.0.0，混版会报 `Cannot read properties of undefined`。本技能按 10.0.0 编写；9.x 维护线仍在更新（9.4.3），不能升级底层依赖的项目可继续停留在 9.x。
- **验证产物**：`npm run build` 后 `npx serve dist`，`curl.exe -I http://localhost:5173/` 确认入口；WebGL 是否真出图只能由浏览器确认，AI 助手通常看不到浏览器画面，请用户看画面和控制台，环境支持读图时用截图核对。
- **无 GPU 环境**：无头/CI 环境无法验证 WebGL，构建通过不等于渲染正确，不要据此报告“已渲染”。
- **数据与坐标**：位置一律 `[经度, 纬度]`；保持 `data` 引用稳定，不要在渲染路径里 `filter`/`map` 生成新数组，否则 GPU 缓冲反复重建。
- **常见症状**：空白画布先查容器高度与底图；数据变了画面不变用 `updateTriggers`；tooltip 无反应是 `pickable` 默认 false。
- **安全与权限**：装包、起 dev server 前先征得用户同意；用 Mapbox 底图时提醒 token 与计费。

## 相关技能

- **maplibre-gl-js** — 开源免 token 的矢量瓦片底图，`MapboxOverlay` 的默认搭档：[../maplibre-gl-js/SKILL.md](../maplibre-gl-js/SKILL.md)
- **mapbox-gl-js** — 矢量瓦片底图与 Style Spec，deck.gl 的常见底图搭档：[../mapbox-gl-js/SKILL.md](../mapbox-gl-js/SKILL.md)
- **openlayers** — 开源 2D WebGIS 库，投影、MVT 与高级交互：[../openlayers/SKILL.md](../openlayers/SKILL.md)
- **leaflet** — 轻量 2D 瓦片地图，适合中小数据量与简单场景：[../leaflet/SKILL.md](../leaflet/SKILL.md)
- **cesiumjs** — 三维地球与 3D Tiles 可视化：[../cesiumjs/SKILL.md](../cesiumjs/SKILL.md)

## 参考资源

- 官方文档与示例：<https://deck.gl/>
- 独立模式快速上手：<https://deck.gl/docs/get-started/using-standalone>
- 与底图集成：<https://deck.gl/docs/get-started/using-with-map>
- 图层目录：<https://deck.gl/docs/api-reference/layers>
- `MapboxOverlay` API：<https://deck.gl/docs/api-reference/mapbox/mapbox-overlay>
- 性能调优指南：<https://deck.gl/docs/developer-guide/performance>
- 源码与发布记录：<https://github.com/visgl/deck.gl>
