# maplibre-gl-js — API 参考

> 本文是 [../SKILL.md](../SKILL.md) 的补充参考：收录完整的类型、参数、命令与示例。先读 SKILL.md 的高频用法，需要细节时再按小节查本文。

## Contents

- 核心 API

---

## 核心 API

### Map 与生命周期

```javascript
import * as maplibregl from 'maplibre-gl';
import 'maplibre-gl/dist/maplibre-gl.css';

const map = new maplibregl.Map({
  container: 'map',
  style: 'https://demotiles.maplibre.org/style.json',
  center: [116.39, 39.91],
  zoom: 5,
  pitch: 0,
  bearing: 0,
  minZoom: 0,
  maxZoom: 18,
  attributionControl: { compact: true },
  hash: true                 // 把视图同步到 URL #zoom/lat/lng
});

map.on('load', () => { /* 样式与初始瓦片就绪后再加图层 */ });
map.on('error', (e) => console.error(e.error));
```

| 阶段 | 判断方式 | 可做什么 |
|------|---------|---------|
| 构造完成 | `new Map()` 返回 | 绑定事件、加控件 |
| 样式就绪 | `map.isStyleLoaded()` / `load` / `style.load` | `addSource` / `addLayer` |
| 瓦片渲染完 | `map.areTilesLoaded()` / `idle` | 截图、批量查询 |
| 销毁 | `map.remove()` | 释放 WebGL 上下文与 Worker |

### 数据源 Source

| `type` | 用途 | 关键字段 |
|--------|------|---------|
| `geojson` | 要素集合，可运行时 `setData` | `data`、`cluster`、`generateId` |
| `vector` | MVT 矢量瓦片 | `tiles` / `url`、`minzoom`、`maxzoom` |
| `raster` | 栅格瓦片底图 | `tiles`、`tileSize`、`attribution` |
| `raster-dem` | 地形高程（Terrarium/Mapbox DEM） | `encoding`、`tileSize` |
| `image` | 单张地理配准图片 | `url`、`coordinates` |

```javascript
map.addSource('pois', { type: 'geojson', data: '/data/poi.geojson' });
map.addSource('dem', {
  type: 'raster-dem',
  url: 'https://demotiles.maplibre.org/terrain-tiles/tiles.json',
  tileSize: 256
});

const src = map.getSource('pois');
src.setData(newGeoJson);          // v6：只传数据，无第二参数
```

### 图层 Layer

图层按 `type` 分类，通过 `filter`、`paint`、`layout` 控制外观。绘制顺序即数组顺序，后加的在上。

```javascript
map.addLayer({
  id: 'pois-circle',
  type: 'circle',
  source: 'pois',
  filter: ['==', ['get', 'kind'], 'station'],
  paint: {
    'circle-radius': ['interpolate', ['linear'], ['zoom'], 6, 3, 14, 12],
    'circle-color': ['match', ['get', 'level'], 'high', '#d7301f', 'mid', '#fc8d59', '#fee08b'],
    'circle-stroke-width': 1,
    'circle-stroke-color': '#ffffff'
  }
});

map.addLayer({
  id: 'pois-label',
  type: 'symbol',
  source: 'pois',
  layout: {
    'text-field': ['get', 'name'],
    'text-size': 12,
    'text-offset': [0, 1.2]
  },
  paint: { 'text-halo-color': '#fff', 'text-halo-width': 1 }
});
```

常用图层类型：`background`、`fill`、`line`、`symbol`、`circle`、`heatmap`、`fill-extrusion`（3D 建筑）、`raster`、`hillshade`、`clip`。

### 表达式与数据驱动样式

表达式是 JSON 数组，第一个元素是操作符。它是 Style Spec 的核心，替换了早期的 `stops` 写法。

```javascript
// 缩放插值
['interpolate', ['linear'], ['zoom'], 4, 1, 10, 6]

// 属性分支
['case', ['>', ['get', 'pop'], 1000000], '#800026', '#feb24c']

// 算术与颜色
map.setPaintProperty('buildings', 'fill-extrusion-height',
  ['*', ['coalesce', ['get', 'height'], 10], 1.0]);

// feature-state 联动（悬停高亮）
map.setPaintProperty('pois-circle', 'circle-opacity',
  ['case', ['boolean', ['feature-state', 'hover'], false], 1, 0.5]);
```

### 控件、Marker 与 Popup

```javascript
map.addControl(new maplibregl.NavigationControl({ visualizePitch: true }), 'top-right');
map.addControl(new maplibregl.ScaleControl({ unit: 'metric' }), 'bottom-left');
map.addControl(new maplibregl.GeolocateControl({ trackUserLocation: true }));
map.addControl(new maplibregl.FullscreenControl());

const marker = new maplibregl.Marker({ color: '#d7301f' })
  .setLngLat([116.39, 39.91])
  .setPopup(new maplibregl.Popup().setHTML('<b>北京</b>'))
  .addTo(map);

marker.togglePopup();
```

### 三维地形与天空

```javascript
map.addSource('dem', {
  type: 'raster-dem',
  url: 'https://demotiles.maplibre.org/terrain-tiles/tiles.json',
  tileSize: 256
});
map.setTerrain({ source: 'dem', exaggeration: 1.5 });
map.setSky({
  'sky-color': '#88c6fc',
  'horizon-color': '#ffffff',
  'fog-color': '#ffffff',
  'sky-horizon-blend': 0.5
});

// 三维建筑
map.addLayer({
  id: 'buildings-3d',
  type: 'fill-extrusion',
  source: 'buildings',
  paint: {
    'fill-extrusion-height': ['get', 'height'],
    'fill-extrusion-base': ['get', 'min_height'],
    'fill-extrusion-color': '#a0a0a0',
    'fill-extrusion-opacity': 0.85
  }
});
```

### 投影切换（含 globe）

样式里写 `projection` 即可切换，无需插件：

```javascript
map.setProjection({ type: 'globe' });
map.setProjection({ type: 'mercator' });

// 实验能力：注册自定义 CRS 平面投影（6.15 起）
maplibregl.addProjection({
  name: 'EPSG:2193',
  projection: /* proj4 转换函数 */ customProjection
});
```

自定义 CRS 属于实验 API，生产环境优先用 Mercator 或 globe。

### 自定义协议与 PMTiles

`addProtocol` 让 `sources` 里的伪协议 URL 由自定义函数加载，PMTiles 就靠它把单文件瓦片包当作任意 z/x/y 请求的源：

```javascript
import { Protocol } from 'pmtiles';

const protocol = new Protocol();
maplibregl.addProtocol('pmtiles', protocol.tile);

map.addSource('basemap', {
  type: 'vector',
  url: 'pmtiles://https://example.com/tiles.pmtiles',
  attribution: 'PMTiles'
});
```

同理可接入 COG 栅格源。协议注册是全局的，同一页面多个 Map 共享；不再使用时 `maplibregl.removeProtocol('pmtiles')`。

### 交互查询与要素状态

```javascript
map.on('click', 'pois-circle', (e) => {
  const feature = e.features[0];
  new maplibregl.Popup()
    .setLngLat(e.lngLat)
    .setHTML(`<b>${feature.properties.name}</b>`)
    .addTo(map);
});

map.on('mousemove', 'pois-circle', (e) => {
  map.getCanvas().style.cursor = 'pointer';
  if (e.features.length) {
    map.setFeatureState(
      { source: 'pois', id: e.features[0].id },
      { hover: true }
    );
  }
});

// 屏幕坐标查要素
const hits = map.queryRenderedFeatures({ layers: ['pois-circle'] });
```

---

