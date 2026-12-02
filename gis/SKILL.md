---
name: gis
description: "Use when processing geospatial data, publishing map services, querying spatial databases, performing geometry operations, running desktop or cloud-native GIS apps, or building web map applications. Index of 45 skills: GDAL, GeoServer, QGIS, PostGIS, DuckDB Spatial, SpatiaLite, JTS, GeoPandas, Shapely, CesiumJS, OpenLayers, Leaflet, MapServer, QGIS Server, PROJ, PDAL, GeoLibre, GeoNode, WhiteboxTools, Mapbox GL JS, deck.gl and more."
license: MIT
metadata:
  category: gis
  tags: "gis, geospatial, mapping, spatial-analysis, vector, raster, server, webmapping"
---

> **父级入口：** [../SKILL.md](../SKILL.md) — 全仓 120 技能总索引
> **全量目录：** [../index/CATALOG.md](../index/CATALOG.md)

## 概述

空间数据处理完整链路：GDAL/QGIS 处理、PostGIS/SpatiaLite/DuckDB 存储、GeoServer/MapServer/QGIS Server 发布、OpenLayers/CesiumJS/Leaflet 可视化，以及 JTS/GEOS/Shapely/GeoPandas 等几何运算库。

## 技能列表

| 技能 | 简介 |
|------|------|
| [gdal](./gdal/SKILL.md) | GDAL 命令行：栅格/矢量处理事实标准 |
| [gdal-api](./gdal-api/SKILL.md) | GDAL/OGR 编程 API（C/C++/Python/.NET） |
| [qgis-process](./qgis-process/SKILL.md) | QGIS 命令行批处理 |
| [geopipe-agent](./geopipe-agent/SKILL.md) | AI 原生 GIS 数据流水线（YAML 驱动） |
| [proj](./proj/SKILL.md) | 坐标转换与投影库（CRS/EPSG，GDAL 底层引擎） |
| [grass-gis](./grass-gis/SKILL.md) | 模块化 GIS 栅格/矢量分析套件 |
| [pdal](./pdal/SKILL.md) | 点云数据处理库（LAS/LAZ，点云界 GDAL） |
| [opendronemap](./opendronemap/SKILL.md) | 无人机影像摄影测量全流程：正射/DSM/点云/3D Tiles |
| [stac-cog-titiler](./stac-cog-titiler/SKILL.md) | 影像云原生全链路：STAC 编目 + COG 存储 + TiTiler 出图 |
| [whitebox-tools](./whitebox-tools/SKILL.md) | Rust 地形/水文/LiDAR 分析引擎（CLI + Python） |
| [postgis](./postgis/SKILL.md) | PostgreSQL 空间数据库扩展 |
| [duckdb-spatial](./duckdb-spatial/SKILL.md) | DuckDB 空间扩展：列式库做空间 SQL 与 GeoParquet |
| [spatialite](./spatialite/SKILL.md) | SQLite 空间扩展：单文件空间数据库、RTree 索引 |
| [jts](./jts/SKILL.md) | Java Topology Suite 几何引擎 |
| [geometry-api-java](./geometry-api-java/SKILL.md) | Esri Geometry API for Java |
| [geometry-api-net](./geometry-api-net/SKILL.md) | Esri Geometry API for .NET |
| [shapely](./shapely/SKILL.md) | Python 几何对象与运算 |
| [geos](./geos/SKILL.md) | C/C++ 几何引擎：PostGIS/QGIS/Shapely 的几何内核 |
| [geopandas](./geopandas/SKILL.md) | Python 矢量空间数据处理 |
| [geoserver](./geoserver/SKILL.md) | 开源地图服务器（WMS/WFS/WMTS/WCS） |
| [geoserver-rest-api](./geoserver-rest-api/SKILL.md) | GeoServer REST API 自动化管理 |
| [geoserver-cloud](./geoserver-cloud/SKILL.md) | GeoServer 云原生微服务架构 |
| [mapserver](./mapserver/SKILL.md) | C 语言 OGC 地图服务引擎（mapfile 驱动） |
| [qgis-server](./qgis-server/SKILL.md) | QGIS 项目直发 OGC 服务的服务端组件 |
| [pyqgis](./pyqgis/SKILL.md) | QGIS Python 二次开发 |
| [cesiumjs](./cesiumjs/SKILL.md) | 高性能 3D 地球可视化 |
| [openlayers](./openlayers/SKILL.md) | 高性能 Web 2D 地图库 |
| [leaflet](./leaflet/SKILL.md) | 轻量级移动端 Web 2D 地图库 |
| [mapbox-gl-js](./mapbox-gl-js/SKILL.md) | WebGL 矢量瓦片地图库（需 access token） |
| [maplibre-gl-js](./maplibre-gl-js/SKILL.md) | 开源矢量瓦片 WebGL 地图（Mapbox GL JS 的 BSD 分支，免 token） |
| [maplibre-native](./maplibre-native/SKILL.md) | C++ 跨平台原生矢量渲染引擎（Android/iOS/桌面/Node） |
| [deck-gl](./deck-gl/SKILL.md) | GPU 大规模地理数据可视化框架 |
| [kepler-gl](./kepler-gl/SKILL.md) | React/Redux 地理数据可视化应用与组件库 |
| [nettopologysuite](./nettopologysuite/SKILL.md) | JTS 的 .NET 移植 |
| [sharpmap](./sharpmap/SKILL.md) | .NET WinForms/Web 地图渲染库 |
| [mapsui](./mapsui/SKILL.md) | .NET 跨平台地图控件 |
| [projnet4geoapi](./projnet4geoapi/SKILL.md) | .NET 坐标参考系与投影引擎（NuGet ProjNet 2.x） |
| [brutile](./brutile/SKILL.md) | .NET 瓦片访问库（HTTP 瓦片源 + MBTiles 离线） |
| [opengis-daf](./opengis-daf/SKILL.md) | 方案驱动 GIS 分析与质检框架（.NET 10 / C# 14） |
| [geolibre](./geolibre/SKILL.md) | 云原生 GIS 应用：浏览器/桌面/Notebook/MCP 四种形态 |
| [geonode](./geonode/SKILL.md) | 地理空间 CMS：Django + GeoServer + PostGIS 数据门户 |
| [opengis-all](./opengis-all/SKILL.md) | 一站式 GIS 全流程索引 |
| [geotools](./geotools/SKILL.md) | Java GIS 工具集 |
| [opengis-utils-for-java](./opengis-utils-for-java/SKILL.md) | OpenGIS Java 实用工具集 |
| [opengis-utils-for-net](./opengis-utils-for-net/SKILL.md) | OpenGIS .NET 实用工具集 |
