# duckdb-spatial — API 参考

> 本文是 [../SKILL.md](../SKILL.md) 的补充参考：收录完整的类型、参数、命令与示例。先读 SKILL.md 的高频用法，需要细节时再按小节查本文。

## Contents

- 核心 API

---

## 核心 API

### 几何构造与序列化

| 函数 | 作用 | 返回 |
|------|------|------|
| ST_Point(x, y) / ST_MakePoint(x, y) | 构造点（两者等价，后者为 PostGIS 兼容名） | GEOMETRY |
| ST_GeomFromText(wkt [, ignore_invalid]) | 从 WKT 解析 | GEOMETRY |
| ST_GeomFromGeoJSON(json) / ST_AsGeoJSON(geom) | GeoJSON fragment 互转 | GEOMETRY / JSON |
| ST_GeomFromWKB(blob) / ST_AsWKB(geom) | WKB 互转 | GEOMETRY / WKB_BLOB |
| ST_MakeEnvelope(minx, miny, maxx, maxy) | 矩形面 | GEOMETRY |
| ST_MakeLine(list_of_points) / ST_MakePolygon(ring) | 线/面构造 | GEOMETRY |
| ST_AsText(geom) / ST_AsWKT(geom) | 输出 WKT（ST_AsText 是 ST_AsWKT 的别名，两者内置） | VARCHAR |
| ST_CRS(geom) / ST_SetCRS(geom, crs) | 读取 / 设置几何的 CRS 标识（内置，DuckDB 1.5+） | VARCHAR / GEOMETRY |

```sql
SELECT ST_AsText(ST_Point(116.39, 39.90))                          AS pt,
       ST_AsText('POLYGON((0 0, 0 1, 1 1, 1 0, 0 0))'::GEOMETRY)   AS poly,
       ST_AsWKB('POINT(1 2)'::GEOMETRY)::BLOB                      AS wkb;
```

字符串可以直接带类型转换写成 'POINT(...)'::GEOMETRY，这是最短路径。CRS 在 DuckDB 里是**类型的一部分**而不是行内隐藏属性：`GEOMETRY('OGC:CRS84')`、`GEOMETRY('EPSG:4326')` 声明列的 CRS，用 ST_CRS / ST_SetCRS 读写，没有 PostGIS 那种 ST_SRID / ST_SetSRID 函数名。

```sql
SELECT ST_CRS('POINT(1 2)'::GEOMETRY('OGC:CRS84'));   -- OGC:CRS84
SELECT typeof(ST_SetCRS('POINT(1 2)'::GEOMETRY, 'OGC:CRS84'));  -- GEOMETRY('OGC:CRS84')
```

CRS 标识必须已在系统目录注册：内置只注册少数常见 CRS（如 OGC:CRS84、OGC:CRS83），加载 spatial 后才会注册 EPSG 全量 7000+ 套，可用 `SELECT * FROM duckdb_coordinate_systems();` 查看。带 CRS 的 GEOMETRY 列要求存储版本 v1.5.0 及以上（DuckDB 2.0 的默认存储版本已满足）。

### 空间关系谓词

| 函数 | 说明 |
|------|------|
| ST_Intersects(a, b) | 相交（含接触） |
| ST_Contains(a, b) / ST_Within(a, b) | 包含 / 被包含 |
| ST_Covers(a, b) / ST_CoveredBy(a, b) | 覆盖（边界计入，比 Contains 宽松） |
| ST_Disjoint(a, b) | 不相交 |
| ST_Touches(a, b) / ST_Crosses(a, b) | 接触 / 穿越 |
| ST_DWithin(a, b, dist) | 距离小于阈值 |
| ST_Intersects_Extent(a, b) | 仅比较包围盒，最快的粗筛 |

```sql
-- 点落在面内：用 EXISTS 半连接，避免笛卡尔积
SELECT c.name
FROM cities c
WHERE EXISTS (
  SELECT 1 FROM countries k
  WHERE ST_Intersects(k.geom, c.geom)
);
```

### 度量与构造

| 函数 | 说明 | 单位 |
|------|------|------|
| ST_Area(geom) | 平面面积（非面返回 0） | 与坐标系一致 |
| ST_Area_Spheroid(geom) | 椭球面积，假定输入为 EPSG:4326 | 平方米 |
| ST_Length(geom) | 平面长度 | 与坐标系一致 |
| ST_Length_Spheroid(geom) | 椭球长度 | 米 |
| ST_Distance(a, b) | 平面距离（忽略 Z） | 与坐标系一致 |
| ST_Distance_Sphere(a, b) | 大圆距离 | 米 |
| ST_Centroid(geom) | 质心 | GEOMETRY |
| ST_Buffer(geom, dist [, num_triangles]) | 缓冲，num_triangles 默认 8 | 与坐标系一致 |
| ST_Simplify / ST_SimplifyPreserveTopology | 简化 | — |
| ST_MakeValid / ST_IsValid | 修复 / 校验 | — |

```sql
-- 经纬度下 ST_Area 的单位是"平方度"，要米制面积就用椭球版本
SELECT name,
       ST_Area(geom)           AS planar_deg2,
       ST_Area_Spheroid(geom)  AS spheroid_m2
FROM countries
ORDER BY spheroid_m2 DESC
LIMIT 5;
```

### 坐标转换

```sql
-- 显式给出源与目标 CRS；always_xy 决定是否强制 x=经度
SELECT ST_AsText(
         ST_Transform(ST_Point(116.39, 39.90), 'EPSG:4326', 'EPSG:3857')
       );

-- 包围盒同样可以转换
SELECT ST_Transform({min_x: -180, min_y: -85, max_x: 180, max_y: 85}::BOX_2D,
                    'EPSG:4326', 'EPSG:3857');
```

CRS 字符串支持 PROJ 认得的写法（'EPSG:4326'、'+proj=longlat +datum=WGS84'、WKT）。ST_Transform 不会替你猜坐标系，源 CRS 必须由你给出。

### 聚合与瓦片

| 函数 | 说明 |
|------|------|
| ST_Union_Agg(geom) | 合并要素（GEOS union） |
| ST_Extent_Agg(geom) | 最小包围盒多边形 |
| ST_Intersection_Agg(geom) | 批量求交 |
| ST_CoverageUnion_Agg(geom) | 覆盖合并（共享边界时更快） |
| ST_AsMVT(row, layer_name, extent, geom_col, id_col) | 生成 Mapbox Vector Tile |
| ST_AsMVTGeom(geom, bounds, extent, buffer, clip) | 裁剪到瓦片边界 |

```sql
-- 按省合并成一条 MultiPolygon，并给出总包围盒
SELECT province,
       ST_AsText(ST_Union_Agg(geom))  AS merged,
       ST_AsText(ST_Extent_Agg(geom)) AS bbox
FROM counties
GROUP BY province;
```

### 文件读写（GDAL 表函数）

| 函数 | 说明 |
|------|------|
| ST_Read(path, ...) | 读矢量文件，参数见下表 |
| ST_Read_Meta(path) | 只读元数据（图层、CRS、字段） |
| ST_ReadSHP(path, encoding) | 不依赖 GDAL 的 Shapefile 读取（快，基础类型） |
| ST_ReadOSM(path) | 直接解析 .osm.pbf，输出原始 Nodes/Ways/Relations |
| ST_Drivers() | 列出编译进来的 GDAL 驱动 |

常用 ST_Read 参数：

| 参数 | 类型 | 说明 |
|------|------|------|
| layer | VARCHAR | 图层名或索引（0 起）；多图层文件必给 |
| spatial_filter_box | BOX_2D | 按包围盒过滤（部分驱动可下推） |
| spatial_filter | WKB_BLOB | 按任意几何过滤 |
| open_options | VARCHAR[] | 透传 GDAL 打开选项，如 FLATTEN_NESTED_ATTRIBUTES=YES |
| allowed_drivers | VARCHAR[] | 限制可用驱动 |
| keep_wkb | BOOLEAN | 返回 wkb_geometry（WKB_BLOB）而非 GEOMETRY |

```sql
-- 单图层文件
CREATE TABLE roads AS SELECT * FROM ST_Read('data/roads.shp');

-- 指定图层 + 包围盒过滤
SELECT * FROM ST_Read('data/city.gpkg',
                      layer := 'buildings',
                      spatial_filter_box := {min_x: 116.0, min_y: 39.5,
                                             max_x: 116.6, max_y: 40.1}::BOX_2D);

-- 先看元数据，再决定读哪个图层
SELECT unnest(layers).name FROM ST_Read_Meta('data/city.gpkg');
```

替换扫描（replacement scan）：.shp、.gpkg、.fgb 三种扩展名可以直接当表名查，无需 ST_Read：

```sql
SELECT * FROM 'data/roads.shp' LIMIT 5;
```

这只是 ST_Read 的语法糖，性能一致；要传参数时仍应显式调用 ST_Read。

