---
name: city2graph
description: "Use when building, combining, or analysing urban and spatial networks in Python with City2Graph 1.2.1: street networks, building-street morphological tessellations, GTFS/GBFS and OpenStreetMap synthetic public transport, origin-destination mobility flows, proximity and contiguity graphs, multi-layer metapaths, isochrones, shortest-path facility accessibility, centrality, and conversion among GeoPandas, NetworkX, rustworkx, and PyTorch Geometric."
license: MIT
metadata:
  category: gis
  tags: "python, geospatial, graph, urban-analytics, gtfs, overture-maps, network-analysis, gnn, pytorch-geometric, morphology"
---

> **项目地址：** <https://github.com/c2g-dev/city2graph>
>
> **官方文档：** <https://city2graph.net>
>
> **最新版本：** 1.2.1（截至 2026-12，[PyPI](https://pypi.org/project/city2graph/) / [GitHub Releases](https://github.com/c2g-dev/city2graph/releases)）；修复加权元路径与异构多重图转 NetworkX 的静默错误，`bridge_nodes()`/`add_metapaths()`/`load_overture_data()` 对未知参数改为抛 `TypeError`，`add_metapaths_by_weight()` 拒绝负权与名为 `edge_type` 的权重列，升级前请检查调用
>
> **许可证：** BSD-3-Clause

## 概述

City2Graph（`import city2graph as c2g`）是面向城市系统与空间网络分析的 Python 库，可将本地 GIS 矢量文件、GeoDataFrame、CSV 表、Overture Maps、GTFS/GBFS 及 OpenStreetMap 公共交通数据统一转换为基于 GeoDataFrame 的单层或多层异构图，并在 GeoPandas、NetworkX、rustworkx 与 PyTorch Geometric 之间无损往返。

核心能力：

- **统一空间图模型**：单层图表示为 `(nodes, edges)`，多层异构图表示为 `({type: gdf}, {(src, rel, dst): gdf})`，始终保留原始节点 ID、几何与 CRS。
- **多源数据接入**：直接支持 GeoPandas 可读的任意本地矢量文件、Overture Maps（道路、建筑、POI、用地、水体、行政区）、GTFS/GBFS（DuckDB 引擎）及基于 OSM 关系或自定义表合成 GTFS。
- **道路与城市形态**：通过 `segments_to_graph` 构建有向/无向路网，通过 `morphological_graph` / `morphological_graphs` 生成建筑泰森多边形（`place`）与街段（`movement`）双层形态图。
- **公共交通与出行流**：通过 `travel_summary_graph` 提取时段内平均行程时间与发车频次，通过 `od_matrix_to_graph` 构建通勤/迁移 OD 有向网络。
- **空间邻接与跨层关联**：提供 `contiguity_graph`、7 种近接图（支持欧氏/曼哈顿/路网距离）、`bridge_nodes`、`group_nodes` 及 `add_metapaths` / `add_metapaths_by_weight`。
- **可达性与图分析互操作**：内置 `network_costs`、`network_cost_matrix`、`create_isochrone`、`dual_graph`、`clip_graph`、`remove_isolated_components`，并支持 `gdf_to_nx` / `nx_to_rx` / `gdf_to_pyg` 双向转换。

适用边界：适合关注空间连通性、路径成本、多图层关联与空间 GNN 的任务；纯空间叠加或属性连接优先用 GeoPandas，栅格/遥感影像或无空间坐标的一般图不适用。

## 环境准备

需要 **Python 3.12–3.14**，核心安装不依赖 Java 或外部路由服务。

```bash
# 核心安装（含 GeoPandas、NetworkX、rustworkx、DuckDB）
pip install city2graph

# 静态制图依赖
pip install matplotlib

# 可选：PyTorch Geometric 异构图张量转换（CPU 版）
pip install "city2graph[cpu]"

# Conda / Mamba
conda install -c conda-forge city2graph

# 验证安装与版本
python -c "import city2graph as c2g; print(c2g.__version__, c2g.is_torch_available())"
```

## 核心 API

所有公开函数统一通过 `c2g.<function>` 调用。距离、缓冲与半径参数一律采用当前投影 CRS 的单位（优先投影到以米为单位的 CRS）。

### 1. 数据加载与路网预处理

| 函数 | 用途 | 关键参数与说明 |
|------|------|----------------|
| `load_overture_data` | 下载 Overture Maps 图层 | `area=`（bbox 或多边形）或 `place_name=`，`types=["segment", "connector", "building", ...]`；需 `overturemaps` 在 `PATH` 中 |
| `process_overture_segments` | 道路切分、通行方向与限速提取 | `connectors_gdf=` 在路口打断；`travel_mode="car"` 生成 `oneway`；`get_speed=True` 生成 `max_speed_kph`；形态分析保持 `travel_mode=None, get_barriers=True` |
| `get_boundaries` | 通过 Nominatim 获取行政区边界 | `place_name: str`，返回 WGS84 多边形 |
| `load_gtfs` / `load_osm_transport` / `create_gtfs` / `load_gbfs` | 读取或生成公交/共享出行 DuckDB 库 | `load_osm_transport` 在无 GTFS 时从 OSM 合成时刻表，配合 `get_gtfs_summary(con)` 检查默认假设；`save_gtfs` 导出标准 `.zip` |

### 2. 图构建与跨层关联

| 函数 | 用途 | 关键说明 |
|------|------|----------|
| `segments_to_graph` | 街段线转路网图 | **默认 `directed=True`**：步行必须设 `directed=False`；驾车必须传 `oneway_col="oneway"`。输入前先 `.explode(ignore_index=True)` |
| `morphological_graph` / `morphological_graphs` | 建筑-街段双层形态图 | 节点层 `"place"` / `"movement"` 的默认 `geometry` 为中心点，测面积/长度需先切换 `tessellation_geometry` / `segment_geometry` |
| `travel_summary_graph` / `get_od_pairs` | GTFS 时段摘要图 / 逐行程段表 | 必须指定 `calendar_start`、`calendar_end`、`start_time`、`end_time`；`travel_time_sec` 仅含乘车时间，不含候车与换乘 |
| `od_matrix_to_graph` | OD 表或方阵转移动流图 | 默认 `include_self_loops=False` 忽略区内流；支持 `matrix_type="edgelist"` 或 `"adjacency"` |
| `contiguity_graph` / `knn_graph` / `fixed_radius_graph` / `delaunay_graph` / `gabriel_graph` / `relative_neighborhood_graph` / `euclidean_minimum_spanning_tree` / `waxman_graph` | 邻接与近接空间图 | 均支持 `distance_metric`（`"euclidean"` / `"manhattan"` / `"network"`）及 `network_gdf` / `network_weight` |
| `bridge_nodes` / `group_nodes` | 跨层近接连接 / 面包含点 | `bridge_nodes` 同样支持通过关键字参数传入 `distance_metric` 与 `network_gdf` |
| `add_metapaths` / `add_metapaths_by_weight` | 多层图间接关系物化 | 按指定关系序列或累计成本阈值生成复合边 |

### 3. 可达性、网络分析与格式转换

| 函数 | 用途 | 关键说明 |
|------|------|----------|
| `network_costs` / `network_cost_matrix` | 最短路径成本表 / CSR 稀疏矩阵 | 起终点必须为点几何；不可达对不会出现在结果表中，汇总均值前用 `.reindex(origins.index)` 统计缺失 |
| `create_isochrone` | 生成等时圈/等距圈多边形 | 驾车有向路网须传 `graph=c2g.gdf_to_nx(nodes, edges, directed=True, multigraph=True)`；`edge_attr` 拼写错误会静默回退到长度 |
| `remove_isolated_components` / `clip_graph` / `filter_graph_by_distance` | 连通分量过滤与子图裁剪 | 有向路网用 `directed=True, connectivity="strong"`；`filter_graph_by_distance` 需先存在 `edge_attr` 列（默认 `"length"`） |
| `gdf_to_nx` / `nx_to_gdf` / `nx_to_rx` / `rx_to_nx` | NetworkX / rustworkx 互转 | 街路网传 `multigraph=True` 保留平行道路；`rx.betweenness_centrality` 不支持边权重 |
| `gdf_to_pyg` / `pyg_to_gdf` / `nx_to_pyg` / `pyg_to_nx` | PyTorch Geometric 互转 | 非数值列会被静默跳过，类别列须先独热编码为浮点；预测张量回写 GIS 须在 `additional_node_cols` 中显式列出 |
| `dual_graph` / `create_tessellation` / `plot_graph` / `validate_gdf` | 双対图、泰森分割、出图与校验 | `dual_graph` 建议使用无向路网；`validate_gdf` 校验手工拼装的节点/边表 |

## 典型工作流

### 工作流 1：本地路网设施可达性与等时圈（输入 → 代码 → 校验产物）

```python
import geopandas as gpd
import city2graph as c2g

crs = 27700  # 替换为研究区的米制投影 CRS
roads = gpd.read_file("roads.gpkg").to_crs(crs).explode(ignore_index=True)
homes = gpd.read_file("homes.gpkg").to_crs(crs)
facilities = gpd.read_file("facilities.gpkg").to_crs(crs)

# 1. 构建步行无向路网并仅保留主连通分量
nodes, edges = c2g.segments_to_graph(roads, directed=False)
nodes, edges = c2g.remove_isolated_components((nodes, edges))
edges["walk_sec"] = edges.length / 1.25  # 4.5 km/h

# 2. 计算每户到最近 3 个设施的沿路步行时间（含接入距离）
home_pts = homes.set_geometry(homes.representative_point())
costs = c2g.network_costs(
    home_pts,
    facilities,
    graph=(nodes, edges),
    weight="walk_sec",
    k=3,
    connect_to="edge",
    include_connection_distance=True,
)
costs["total_sec"] = costs["cost"] + costs["connection_distance"] / 1.25
homes["mean_walk_min"] = (
    costs.groupby("origin")["total_sec"].mean().reindex(homes.index) / 60
)

# 3. 生成 2 分钟与 5 分钟步行覆盖区并导出
reach = c2g.create_isochrone(
    nodes=nodes,
    edges=edges,
    center_point=facilities.geometry,
    threshold=[120, 300],
    edge_attr="walk_sec",
    method="buffer",
    buffer_distance=25,
)
homes.to_file("access.gpkg", layer="homes")
reach.to_file("access.gpkg", layer="catchments")
# 产物校验：检查缺失比例与非空图层
print("unreachable homes:", homes["mean_walk_min"].isna().sum(), "catchments:", len(reach))
```

### 工作流 2：多层形态图 + 设施包含关系 + PyG 转换

```python
import geopandas as gpd
import city2graph as c2g

buildings = gpd.read_file("buildings.gpkg").to_crs(27700)
roads = gpd.read_file("roads.gpkg").to_crs(27700).explode(ignore_index=True)
facilities = gpd.read_file("facilities.gpkg").to_crs(27700)

# 1. 构建建筑单元（place）与街段（movement）双层形态图
nodes, edges = c2g.morphological_graph(buildings, roads, primary_barrier_col=None)

# 2. 叠加设施图层并建立空间包含关系
cells = nodes["place"].set_geometry("tessellation_geometry")
_, inside = c2g.group_nodes(cells, facilities)
nodes["facility"] = facilities
edges[("place", "contains", "facility")] = inside[("polygon", "covers", "point")]

# 3. 转为 PyTorch Geometric HeteroData（需 city2graph[cpu]）
if c2g.is_torch_available():
    nodes["place"]["cell_area"] = cells.area
    data = c2g.gdf_to_pyg(nodes, edges, node_feature_cols={"place": ["cell_area"]})
    print(data)
```

### 工作流 3：无 GTFS 时基于 OSM 合成公交网络

```python
import city2graph as c2g

con = c2g.load_osm_transport(
    place_name="Liverpool, UK",
    modes=["train"],
    service_date="20261104",
)
# 校验产物与合成假设（发车间隔、均速、运行时间窗均为模型假设）
report = c2g.get_gtfs_summary(con)
print(report["summary"].T)
stops, rides = c2g.travel_summary_graph(
    con,
    directed=True,
    calendar_start="20261104",
    calendar_end="20261104",
    start_time="08:00:00",
    end_time="09:00:00",
)
c2g.save_gtfs(con, "from_osm_gtfs.zip", overwrite=True)
```

## 常见问题（FAQ）

| 报错 / 异常现象 | 原因 | 处置 |
|----------------|------|------|
| 步行路径异常偏长或大量起终点不可达 | `segments_to_graph(roads)` 默认 `directed=True`，未传 `oneway_col` 时全部道路按绘制方向单行化 | 步行显式传 `directed=False`；驾车传 `directed=True, oneway_col="oneway"` |
| `create_isochrone` 驾车等时圈忽略单行道 | 直接传 `nodes=` / `edges=` 时内部按无向图处理 | 先构建有向图 `g = c2g.gdf_to_nx(nodes, edges, directed=True, multigraph=True)` 再传 `graph=g` |
| `create_isochrone` 结果看似正常但按距离计算而非时间 | `edge_attr` 列名拼写错误时静默回退到边长 | 从 `edges.columns` 核对精确列名，并填充缺失值 |
| 部分道路在构图后消失 | `segments_to_graph` 会丢弃 `MultiLineString` | 构图前执行 `roads = roads.explode(ignore_index=True)` |
| `morphological_graph` 节点 `.area` 或 `.length` 全为 `0` | `"place"` 与 `"movement"` 层的活动几何列是中心点 | 测算或导出前切换 `.set_geometry("tessellation_geometry")` 或 `.set_geometry("segment_geometry")` |
| `gdf_to_pyg` 生成的 `data.x` 列数少于预期，或预测列未回到 GeoDataFrame | 文本/布尔/类别列会被静默跳过；新增张量需显式声明 | 先独热编码为 `float` 并检查 `data.x.shape`；`pyg_to_gdf` 中传入 `additional_node_cols=[...]` |
| `filter_graph_by_distance` 未过滤任何边 | 默认按 `edge_attr="length"` 过滤，该列不存在时静默返回全图 | 调用前显式赋值 `edges["length"] = edges.length` |

## AI 使用建议

- **执行环境与版本探测**：运行前先检查 `python -c "import city2graph as c2g; print(c2g.__version__)"`；未安装 PyTorch 时跳过 `gdf_to_pyg` 路径，避免触发 `ImportError`。
- **坐标系与边界效应**：所有图层统一转换到同一米制投影 CRS 后再构图；路网与形态分析在研究区外围保留缓冲余量，避免边界单元指标偏低或偏高。
- **连通性与缺失核验**：构图后必查主连通分量占总路网长度比例；使用 `network_costs` 计算均值时先 `.reindex(origins.index)` 并单独报告不可达起点数量。
- **公共交通口径透明化**：`travel_summary_graph` 的 `travel_time_sec` 仅反映车内行驶时间，完整出行时间需叠加候车、进站与换乘成本；使用 `load_osm_transport` 生成数据时必须报告 `get_gtfs_summary(con)["assumptions"]` 中的模型假设。
- **网络访问与导出安全**：`load_overture_data` 与 `load_osm_transport` 需要联网并可能遭遇上游限流，建议尽早落盘复用；导出 GeoPackage 前移除包含列表对象的嵌套列（如 Overture 的 `road_flags`、`connectors`）。

## 相关技能

- [geopandas](../geopandas/SKILL.md) — Python 矢量空间数据读取、CRS 变换与空间连接（City2Graph 的基础数据结构）
- [shapely](../shapely/SKILL.md) — 几何校验、交叉口打断（`shapely.node`）与多边形化
- [duckdb-spatial](../duckdb-spatial/SKILL.md) — DuckDB 空间 SQL（与 City2Graph 的 GTFS/GBFS DuckDB 连接配合）
- [proj](../proj/SKILL.md) — 投影坐标系与 EPSG 转换基础

## 参考资源

- 官方文档与教程：<https://city2graph.net>
- 官方 Agent Skill 页面：<https://city2graph.net/latest/agent-skills.html>
- GitHub 源码仓库：<https://github.com/c2g-dev/city2graph>
- PyPI 包页面：<https://pypi.org/project/city2graph/>
- 学术论文：Sato, Y., Pietrostefani, E., Mahabir, R., & Arribas-Bel, D. (2026). *Computers, Environment and Urban Systems*, 130, 102492. <https://doi.org/10.1016/j.compenvurbsys.2026.102492>
