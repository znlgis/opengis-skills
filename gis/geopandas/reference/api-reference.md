# geopandas — API 参考

> 本文是 [../SKILL.md](../SKILL.md) 的补充参考：收录完整的类型、参数、命令与示例。先读 SKILL.md 的高频用法，需要细节时再按小节查本文。

## Contents

- IO 模块

---

## IO 模块

### 文件读写

```python
gpd.read_file(filename, bbox=None, mask=None, columns=None, rows=None, engine=None, **kwargs)
gdf.to_file(filename, driver=None, schema=None, index=None, **kwargs)
gpd.list_layers(filename)       # → DataFrame (layer_name, geometry_type)
gpd.read_file_info(filename, layer=None)  # → dict（1.2 新增，pyogrio.read_info 的别名）
```

- `engine="pyogrio"`（默认，装了就用）或 `"fiona"`；可用 `gpd.options.io_engine` 全局指定
- `read_file(..., fid_as_index=True)`（pyogrio）把文件内的 feature id 用作索引 —— GeoPackage 的 fid 默认不在列里
- `read_file(..., use_arrow=True)`（pyogrio + pyarrow）走 Arrow 通道，官方称读速可提升 2–4 倍

**支持的文件格式（扩展名 → 驱动）：**

| 扩展名 | 驱动 |
|--------|------|
| `.shp` | ESRI Shapefile |
| `.json`, `.geojson` | GeoJSON |
| `.geojsonl`, `.geojsons` | GeoJSONSeq |
| `.gpkg` | GPKG (GeoPackage) |
| `.gml`, `.xml` | GML |
| `.gpx` | GPX |
| `.csv` | CSV |
| `.fgb` | FlatGeobuf |
| `.dxf` | DXF |
| `.tab`, `.mif`, `.mid` | MapInfo File |

引擎选项：`"pyogrio"`（默认）或 `"fiona"`。支持所有 GDAL/OGR 驱动。

### GeoParquet / Feather

```python
gpd.read_parquet(path, columns=None, storage_options=None, bbox=None, **kwargs)
gpd.read_feather(path, columns=None, **kwargs)
gdf.to_parquet(path, compression="snappy", geometry_encoding="WKB",
               write_covering_bbox=False, schema_version=None, **kwargs)
gdf.to_feather(path, compression=None, schema_version=None, **kwargs)
```

GeoParquet 规范版本：`schema_version` 可取 `"0.1.0"`、`"0.4.0"`、`"1.0.0"`、`"1.1.0"`、`"2.0.0"`，不传时默认写最新的稳定版 1.1.0。几何编码：`"WKB"`（默认）、`"geoarrow"`（GeoParquet 1.1 起，实验性）。

1.2 的变化：`read_parquet` / `to_parquet` 支持（当时定义中的）GeoParquet 2.0 规范；`read_parquet` 可直接读 HTTP/HTTPS 上的文件（`storage_options` 透传给 urllib）；`to_parquet` 写入的 `attrs` 会在 `read_parquet` 时读回；`write_covering_bbox=True` 写出的 `bbox` 列可让后续 `read_parquet(bbox=...)` 做过滤读取。

### Arrow (GeoArrow)

```python
gdf.to_arrow(geometry_encoding="WKB", interleaved=True, include_z=None)
GeoDataFrame.from_arrow(table, geometry=None, to_pandas_kwargs=None)
gs.to_arrow(geometry_encoding="WKB", interleaved=True, include_z=None)
GeoSeries.from_arrow(arr, **kwargs)
```

### PostGIS

```python
gpd.read_postgis(sql, con, geom_col="geom", crs=None, index_col=None, ...)
gdf.to_postgis(name, con, schema=None, if_exists="fail", index=False, ...)
```

需要：`SQLAlchemy` + `GeoAlchemy2` + `psycopg`/`psycopg2`。

### WKB/WKT 与坐标构造

```python
gpd.points_from_xy(x, y, z=None, crs=None)  # → GeometryArray
GeoSeries.from_wkb(data, crs=None, on_invalid="raise")
GeoSeries.from_wkt(data, crs=None, on_invalid="raise")
GeoSeries.from_xy(x, y, z=None, crs=None)
```

---

