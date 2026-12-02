# deck-gl — API 参考

> 本文是 [../SKILL.md](../SKILL.md) 的补充参考：收录完整的类型、参数、命令与示例。先读 SKILL.md 的高频用法，需要细节时再按小节查本文。

## Contents

- 核心 API

---

## 核心 API

### Deck 初始化（独立模式）

```javascript
import {Deck} from '@deck.gl/core';

const deck = new Deck({
  initialViewState: {longitude: -122.4, latitude: 37.74, zoom: 11},
  controller: true,          // 设为 true 启用拖拽/缩放/旋转
  layers: [],
  getTooltip: ({object}) => object,
  useDevicePixels: true      // 设 false 可显著降低高分屏下的像素开销
});

deck.setProps({layers: []}); // 后续增量更新，勿重建 Deck 实例
```

| 选项 | 说明 |
|------|------|
| `canvas` | 目标 canvas（HTMLCanvasElement 或 id）；未提供时自动创建 |
| `initialViewState` / `viewState` | 非受控 / 受控视口；受控模式下由外部框架驱动相机 |
| `controller` | 交互控制器，`true` 启用默认平移缩放 |
| `views` | 视图定义，缺省为单个 `MapView` |
| `layers` | 图层数组，顺序即绘制顺序（后者在上） |
| `getTooltip` | 返回字符串/对象生成 tooltip，返回 `null` 不显示 |
| `useDevicePixels` / `pickingRadius` | 是否按设备像素比渲染；拾取容差（像素） |

### 图层通用属性

| 属性 | 说明 |
|------|------|
| `id` | 图层唯一标识，用于匹配前后两次渲染、定位 picking 结果 |
| `data` | 数据源：数组、URL、Promise、异步可迭代对象或二进制列 |
| `pickable` | 是否参与拾取，默认 `false`；仅在需要 tooltip/点击时开启 |
| `visible` / `opacity` | 显隐开关（优于增删图层）与整体透明度 0-1 |
| `updateTriggers` | 指定访问器失效条件，只重建受影响属性而非全部缓冲 |
| `get*` 访问器 | 函数或常量；常量在更新时开销极低 |

### ScatterplotLayer（散点）

```javascript
import {ScatterplotLayer} from '@deck.gl/layers';

new ScatterplotLayer({
  id: 'stations',
  data: 'https://raw.githubusercontent.com/visgl/deck.gl-data/master/website/bart-stations.json',
  getPosition: d => d.coordinates,     // [经度, 纬度]
  getRadius: d => Math.sqrt(d.exits),  // 半径，默认单位米
  getFillColor: [255, 140, 0],
  stroked: true,
  getLineColor: [0, 0, 0],
  getLineWidth: 10,
  radiusScale: 6,
  radiusMinPixels: 1,   // 缩小后不消失
  radiusMaxPixels: 20,  // 放大后不过分膨胀
  pickable: true
});
```

`radiusUnits` 默认 `'meters'`，需固定像素半径时设为 `'pixels'`；`getFillColor` / `getLineColor` 优先于通用的 `getColor`。

### GeoJsonLayer（GeoJSON 复合图层）

一个 `GeoJsonLayer` 会按几何类型自动拆成面、线、点、文字等子图层，渲染顺序在内部已处理。

```javascript
import {GeoJsonLayer} from '@deck.gl/layers';

new GeoJsonLayer({
  id: 'geojson',
  data: 'https://raw.githubusercontent.com/visgl/deck.gl-data/master/website/bart.geo.json',
  filled: true,             // 默认 true
  stroked: true,            // 默认 true
  extruded: false,          // 按 getElevation 沿 z 轴拉伸
  pointType: 'circle+text', // circle / icon / text，可用 + 组合
  pickable: true,
  getFillColor: [160, 160, 180, 200],
  getLineColor: f => f.properties.color
    ? f.properties.color.match(/[0-9a-f]{2}/g).map(x => parseInt(x, 16))
    : [0, 0, 0],
  getLineWidth: 20,
  getPointRadius: 4,
  getText: f => f.properties.name,
  getTextSize: 12
});
```

| 属性 | 默认值 | 说明 |
|------|--------|------|
| `getFillColor` / `getLineColor` | `[0, 0, 0, 255]` | 面与圆的填充色 / 轮廓色，RGBA 0-255 |
| `getPointRadius` | `1` | 点半径，透传给内部 ScatterplotLayer 的 `getRadius` |
| `getElevation` | `1000` | 仅 `extruded: true` 时生效 |
| `pointType` | `'circle'` | 点渲染方式 |

### TileLayer 与 MVTLayer（瓦片）

`TileLayer` 按当前视口动态加载切片，只保留可见瓦片；`MVTLayer` 继承自 `TileLayer`，专门加载 Mapbox Vector Tiles。

```javascript
import {TileLayer} from '@deck.gl/geo-layers';
import {BitmapLayer} from '@deck.gl/layers';

new TileLayer({
  id: 'osm-tiles',
  data: 'https://tile.openstreetmap.org/{z}/{x}/{y}.png',
  minZoom: 0,
  maxZoom: 19,
  tileSize: 512,
  renderSubLayers: props => {
    const {boundingBox} = props.tile;
    return new BitmapLayer(props, {
      data: null,
      image: props.data,
      bounds: [boundingBox[0][0], boundingBox[0][1], boundingBox[1][0], boundingBox[1][1]]
    });
  },
  pickable: true
});
```

`renderSubLayers` 缺省返回 `GeoJsonLayer`；`getTileData` 自定义加载逻辑，其 `tile` 参数含 `index`、`id`、`url`、`bbox` 与 `signal`（AbortSignal，应透传给 `fetch`，并在 `aborted` 时返回空值以免污染缓存）。`refinementStrategy` 可取 `'best-available'`（默认）、`'no-overlap'`、`'never'`。

```javascript
import {MVTLayer} from '@deck.gl/geo-layers';

new MVTLayer({
  id: 'carto-streets',
  data: ['https://tiles-a.basemaps.cartocdn.com/vectortiles/carto.streets/v1/{z}/{x}/{y}.mvt'],
  minZoom: 0,
  maxZoom: 14,
  binary: true,            // 默认 true，二进制解析快 2-3 倍
  getFillColor: f => [240, 240, 240],
  getLineColor: [192, 192, 192],
  getPointRadius: 2,
  pointRadiusUnits: 'pixels',
  stroked: false,
  pickable: true
});
```

`data` 也接受 TileJSON URL 或对象；`getRenderedFeatures()` 可取出当前可见要素的 GeoJSON，但开销较大，应按需防抖调用。

### 聚合图层

聚合图层在 GPU 上把大量点归并为可读的视觉单元；`gpuAggregation`（默认 `true`）在设备不支持时自动回退到 CPU。

```javascript
import {HexagonLayer} from '@deck.gl/aggregation-layers';

new HexagonLayer({
  id: 'hexagon',
  data: 'https://raw.githubusercontent.com/visgl/deck.gl-data/master/website/sf-bike-parking.json',
  getPosition: d => d.COORDINATES,
  getColorWeight: d => d.SPACES,
  getElevationWeight: d => d.SPACES,
  radius: 200,            // 六边形边长（米）
  extruded: true,         // 渲染为 3D 柱体
  elevationScale: 4,
  coverage: 1,            // 半径系数 0-1，控制间隙
  elevationRange: [0, 1000],
  colorRange: [[255, 255, 178], [254, 204, 92], [253, 141, 60], [240, 59, 32], [189, 0, 38], [128, 0, 38]],
  pickable: true          // PickingInfo.object 含 count / elevationValue / colorValue
});
```

```javascript
import {ScreenGridLayer, HeatmapLayer} from '@deck.gl/aggregation-layers';

new ScreenGridLayer({
  id: 'screen-grid',
  data: 'https://raw.githubusercontent.com/visgl/deck.gl-data/master/website/sf-bike-parking.json',
  getPosition: d => d.COORDINATES,
  getWeight: d => d.SPACES,
  cellSizePixels: 50,     // 屏幕像素网格边长，默认 100
  gpuAggregation: true,
  aggregation: 'SUM',     // SUM / MEAN / MIN / MAX / COUNT
  colorDomain: null,      // 留空则运行时按实际最值自动设定
  opacity: 0.8
});

new HeatmapLayer({
  id: 'heatmap',
  data: 'https://raw.githubusercontent.com/visgl/deck.gl-data/master/website/sf-bike-parking.json',
  getPosition: d => d.COORDINATES,
  getWeight: d => d.SPACES,
  radiusPixels: 25,        // 默认 30
  aggregation: 'SUM',      // SUM / MEAN
  intensity: 1,
  threshold: 0.05,         // 低权重像素按 alpha 淡出
  weightsTextureSize: 2048 // 调小可提速但有像素化
});
```

### 与 MapLibre / Mapbox 底图集成

两种模式：**叠加（overlaid）** 是两块独立 canvas 上下叠放、相机同步，各库独立渲染，兼容性最好；**交错（interleaved）** 是 deck.gl 直接渲染进底图的 WebGL2 上下文，deck 图层可被底图标注、3D 建筑遮挡，但要求底图暴露相应开发接口，且**底图必须是 WebGL2 上下文**。

```javascript
import {MapboxOverlay} from '@deck.gl/mapbox';
import {ScatterplotLayer} from '@deck.gl/layers';
import maplibregl from 'maplibre-gl';
import 'maplibre-gl/dist/maplibre-gl.css';

const map = new maplibregl.Map({
  container: 'map',
  style: 'https://demotiles.maplibre.org/style.json',
  center: [0.45, 51.47],
  zoom: 11
});

map.once('load', () => {
  const overlay = new MapboxOverlay({
    interleaved: true,   // false 即为叠加模式
    layers: [
      new ScatterplotLayer({
        id: 'deck-point',
        data: [{position: [0.45, 51.47]}],
        getPosition: d => d.position,
        getFillColor: [255, 0, 0, 100],
        getRadius: 1000,
        beforeId: 'waterway-label' // 交错模式插入位置；Mapbox v3 Standard 样式用 slot: 'bottom'
      })
    ],
    getTooltip: ({object}) => object && '命中'
  });
  map.addControl(overlay);

  overlay.setProps({layers: [/* 更新后的图层 */]}); // 后续更新
});
```

`MapboxOverlay` 接受与 `Deck` 相同的 props，但 `viewState` / `initialViewState` / `controller` / `canvas` / `parent` / `device` 由内部托管；交错模式下 `useDevicePixels` 被忽略。使用 Mapbox 时把 `maplibregl` 换成 `mapbox-gl` 并配置 `accessToken`。React 场景推荐用 react-map-gl 的 `useControl` 挂载：

```javascript
import {Map, useControl} from 'react-map-gl/maplibre';
import {MapboxOverlay} from '@deck.gl/mapbox';

function DeckGLOverlay(props) {
  const overlay = useControl(() => new MapboxOverlay(props));
  overlay.setProps(props);
  return null;
}
```

### 交互与拾取

拾取由 GPU 离屏渲染实现，回调中的 `info` 含 `object`（原始数据项）、`index`、`layer`、`coordinate`、`x` / `y`（屏幕坐标）。聚合图层的 `object` 是聚合单元而非原始点，含 `count`、`elevationValue`、`colorValue` 等字段。

```javascript
const deck = new Deck({
  initialViewState: {longitude: -122.4, latitude: 37.74, zoom: 11},
  controller: true,
  layers: [layer],
  onClick: ({object, coordinate}) => console.log(object, coordinate),
  onHover: ({object}) => { hoveredId = object ? object.id : null; }
});

deck.pickObject({x: 100, y: 100, radius: 4, layerIds: ['stations']}); // 程序化拾取
```

---

