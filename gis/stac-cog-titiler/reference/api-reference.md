# stac-cog-titiler — API 参考

> 本文是 [../SKILL.md](../SKILL.md) 的补充参考：收录完整的类型、参数、命令与示例。先读 SKILL.md 的高频用法，需要细节时再按小节查本文。

## Contents

- 核心概念与命令

---

## 核心概念与命令

### COG：为什么它能按需出图

普通 GeoTIFF 的行按整幅宽存储，读一个小窗口也要下载大段数据。COG 做了三件事：

| 特性 | 作用 |
|------|------|
| 内部 tile（默认 512×512） | 任意窗口只需读少数几个 tile |
| 内部 overview 金字塔 | 缩小时直接读低分辨率层，不用全量重采样 |
| 头部元数据前置 | 客户端读前几百字节即可知道尺寸、分块、概览信息 |

因此服务端只需 `Range: bytes=...` 请求几次，就能取出渲染一片瓦片所需的数据——这是 TiTiler 能做到「不落盘、不预切」的前提。

### rio-cogeo：生成与校验

```bash
# 生成 COG（deflate 压缩，默认 512 分块，自动建 overview）
rio cogeo create input.tif output_cog.tif

# 常用选项
rio cogeo create input.tif output_cog.tif \
  --cog-profile deflate \        # deflate | zstd | lzw | jpeg | webp
  --overview-resampling bilinear \   # 建 overview 用的重采样算法（默认 nearest）
  --overview-level 6 \               # 从第 6 级开始建 overview；省略则自动选到最小 overview 小于 blocksize
  --blocksize 512 \                  # 覆盖 profile 的内部 tile 尺寸
  --nodata 0                      # 显式声明 nodata

# 校验是否符合 COG 规范
rio cogeo validate output_cog.tif

# 查看栅格与 COG 结构信息
rio cogeo info output_cog.tif
```

`validate` 通过是上云前的硬门槛；报错会指出缺失 overview、分块顺序不合法或未按 tile 组织。注意 `--overview-level` 是**从第几级开始建 overview**，不是"建几级金字塔"；省略时 rio-cogeo 自动建到最小 overview 小于内部 blocksize 为止。

### STAC：元数据模型

三层模型，逐层收窄：

```text
Catalog（目录，可嵌套）
  └── Collection（数据集，定义时空范围与许可）
        └── Item（单景，一个 datetime + 几何 + assets）
```

Item 的关键字段是 `id`、`bbox`、`geometry`、`properties.datetime`，以及 `assets`——资产用 `href` 指向对象存储里的 COG：

```json
{
  "type": "Feature",
  "stac_version": "1.1.0",
  "id": "S2B_32TMT_20260101",
  "bbox": [116.1, 39.7, 116.6, 40.1],
  "geometry": { "type": "Polygon", "coordinates": [[]] },
  "properties": { "datetime": "2026-01-01T03:20:00Z", "eo:cloud_cover": 3.2 },
  "assets": {
    "visual": {
      "href": "s3://bucket/cogs/S2B_32TMT_20260101.tif",
      "type": "image/tiff; application=geotiff; profile=cloud-optimized",
      "roles": ["data"]
    }
  },
  "links": []
}
```

用 pystac 构造与校验，避免手写 JSON 出错：

```python
import pystac

item = pystac.Item(
    id="S2B_32TMT_20260101",
    geometry=footprint,
    bbox=bbox,
    datetime=dt,
    properties={"eo:cloud_cover": 3.2},
)
item.add_asset("visual", pystac.Asset(
    href="s3://bucket/cogs/S2B_32TMT_20260101.tif",
    media_type=pystac.MediaType.COG,
    roles=["data"],
))
item.set_self_href("./S2B_32TMT_20260101/S2B_32TMT_20260101.json")
item.save_object()
```

### STAC API：stac-fastapi + pgstac

```bash
# 配置连接（.env 或环境变量）
export PGUSER=username PGPASSWORD=password PGDATABASE=postgis PGHOST=localhost PGPORT=5439
export STAC_FASTAPI_TITLE="My STAC API"
export STAC_FASTAPI_DESCRIPTION="Imagery catalog"

# 启动
uvicorn stac_fastapi.pgstac.app:app --host 0.0.0.0 --port 8080
```

数据库需先安装 pgstac 结构（`pgstac-migrate migrate`，需超级用户权限），并授权：

```bash
psql -d postgres://username@localhost:5439/postgis -c "GRANT pgstac_admin TO username"
```

检索走标准 STAC API：

```bash
# 集合与条目
curl -s 'http://localhost:8080/collections' | head -c 300
curl -s 'http://localhost:8080/collections/sentinel-2/items?limit=5'

# bbox + 时间 + 字段过滤（CQL2 需对应扩展）
curl -s 'http://localhost:8080/search?bbox=116,39,117,41&datetime=2026-01-01/2026-12-31&limit=10'
```

Python 客户端（推荐，处理分页与重试）：

```python
from pystac_client import Client

catalog = Client.open("http://localhost:8080")
search = catalog.search(
    collections=["sentinel-2"],
    bbox=[116, 39, 117, 41],
    datetime="2026-01-01/2026-12-31",
    max_items=20,
)
items = list(search.items())
```

### TiTiler：动态切片

`/cog` 端点直接对一个 COG 出图，`url` 为查询参数（需 URL 编码）：

```bash
COG='https%3A%2F%2Fexample.com%2Fcog%2Fdem.tif'

# TileJSON（前端地图直接用的配置）
curl "http://localhost:8000/cog/WebMercatorQuad/tilejson.json?url=${COG}"

# 单张瓦片
curl "http://localhost:8000/cog/tiles/WebMercatorQuad/8/210/98.png?url=${COG}" -o tile.png

# 基础信息与统计
curl "http://localhost:8000/cog/info?url=${COG}"
curl "http://localhost:8000/cog/statistics?url=${COG}"

# 预览图（不切瓦片）
curl "http://localhost:8000/cog/preview.png?url=${COG}&max_size=512" -o preview.png
```

`/stac` 端点直接对 **STAC Item JSON 的 URL** 出图，`url` 指向 Item 本身的 JSON 地址，`assets` 指定要读的资产名（必填）：

```bash
ITEM='https%3A%2F%2Fexample.com%2Fstac%2FS2B_32TMT_20260101.json'

curl "http://localhost:8000/stac/tiles/WebMercatorQuad/10/420/196.png?url=${ITEM}&assets=visual"
curl "http://localhost:8000/stac/WebMercatorQuad/tilejson.json?url=${ITEM}&assets=visual"
```

多资产组合（如多波段分别存放在不同资产）用重复的 `assets` 参数：`assets=red&assets=green&assets=blue`。

常用渲染参数（对所有 `/tiles` 端点通用）：

| 参数 | 作用 | 示例 |
|------|------|------|
| `bidx` | 波段组合 | `bidx=1&bidx=2&bidx=3` |
| `rescale` | 线性拉伸区间 | `rescale=0,4000` |
| `colormap_name` | 命名色带 | `colormap_name=terrain` |
| `resampling` | 重采样算法 | `resampling=bilinear` |
| `nodata` | 覆盖 nodata | `nodata=0` |
| `max_size` | 预览最大边长 | `max_size=512` |

### MosaicJSON：多景虚拟镶嵌

当范围跨多景时，用 MosaicJSON 把多个 COG 组织成一张虚拟镶嵌图，TiTiler 的 `/mosaicjson` 端点按瓦片动态挑选数据源：

```bash
python -m pip install "cogeo-mosaic==9.2.0"

# 由 COG 列表生成 MosaicJSON
cogeo-mosaic create cogs.txt -o mosaic.json --minzoom 8 --maxzoom 14
```

```bash
curl "http://localhost:8000/mosaicjson/WebMercatorQuad/tilejson.json?url=https%3A%2F%2Fexample.com%2Fmosaic.json"
```

---

