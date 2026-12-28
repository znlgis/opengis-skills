---
name: opengis-skills
description: "Use when AI coding assistant needs GIS/CAD/C#/AI/IoT/3D domain expertise. Index of 121 skills across 8 categories: gis (46), cad (21), csharp (12), ai (17), iot (4), 3d (6), demos (4), others (11). Tag-based search and on-demand loading for GDAL, GeoServer, MapServer, Leaflet, PROJ, PostGIS, DuckDB Spatial, GeoLibre, JTS, CesiumJS, FreeCAD, Blender, OpenSCAD, OCCT, NPOI, SqlSugar, Furion, Serilog, Dify, Ollama, LangChain, vLLM, MinerU, SuperSplat, Home Assistant, CHAGS, MathMindForge and more."
license: MIT
metadata:
  tags: "gis, cad, csharp, ai, iot, 3d, geospatial, spatial-analysis, dotnet, opensource"
---

## 概述

面向 AI 编程助手 / Agent 的技能库：**8 个分类、121 个项目技能**。三层渐进披露：根入口（本文件，只做路由）→ 分类索引 → 项目技能；详细参数与长示例下沉到技能目录的 `reference/*.md`。

> **不要一次性加载整个技能库**：121 个项目技能的 `SKILL.md` 正文合计约 125 万字符（≈31 万 tokens），任何上下文都装不下。按下面的流程只读 1–2 个文件。

## 默认加载流程（三步）

1. **先检索**：`python scripts/find-skill.py "用户需求关键词"` → 最多 5 条命中（技能路径 + 一句话 + 标签），输出上限 400 字符。
2. **只读命中的 1 个** `<category>/<skill>/SKILL.md`（单文件上限 14000 字符 / 500 行）。
3. **需要完整参数或长示例**时，按该技能文末的链接读 `reference/*.md`，一次读一节。

## 分类导航

| 分类 | 覆盖领域 |
|------|---------|
| [GIS（46）](./gis/SKILL.md) | 空间数据、地图服务、空间数据库、几何运算、Web 地图 |
| [CAD（21）](./cad/SKILL.md) | 几何内核、参数化建模、2D 制图、BIM/IFC、PCB、AutoCAD 二次开发 |
| [C#（12）](./csharp/SKILL.md) | .NET 框架、ORM、Office 文件、日志/弹性/后台任务、监控与代码保护 |
| [AI（17）](./ai/SKILL.md) | LLM 应用、RAG、本地推理与服务、文档解析、终端编码代理、智能体框架 |
| [IoT（4）](./iot/SKILL.md) | RP2040/MicroPython、ESPHome 固件、Node-RED 数据流、Home Assistant |
| [3D（6）](./3d/SKILL.md) | 3D 高斯泼溅、全景查看器、AEC/BIM 三维处理、CSG 建模、点云/网格 |
| [演示（4）](./demos/SKILL.md) | 可运行的 Vue 3 + Vite 示例：全景联动、数据大屏、LLM 融合、GeoServer 图层树 |
| [其它（11）](./others/SKILL.md) | Go、RPA、自托管邮件/证书/容器工具、音视频处理、儿童教育游戏 |

## 索引文件（生成物，请勿手改）

| 文件 | 用途 |
|------|------|
| [index/CATALOG.md](./index/CATALOG.md) | 121 个技能全量目录（人工浏览 / 检索兜底，勿整篇加载） |
| [index/TAGS.md](./index/TAGS.md) | 标签 → 技能 |
| `index/skills.json` | 机器索引，`scripts/find-skill.py` 的数据源 |

## 常用任务速查

```text
Shapefile/GeoJSON 互转、重投影、栅格裁切   ->  gis/gdal
Python 面/线几何运算（缓冲、叠加、相交）    ->  gis/shapely
发布 WMS/WFS、REST 自动发布图层            ->  gis/geoserver
QGIS 无界面批处理 / PyQGIS 脚本             ->  gis/qgis-process、gis/pyqgis
空间 SQL（PostgreSQL/SQLite/DuckDB）        ->  gis/postgis、gis/spatialite、gis/duckdb-spatial
Web 2D / 3D 地图                            ->  gis/openlayers、gis/cesiumjs
.NET Excel / Web API / ORM                  ->  csharp/npoi、csharp/furion、csharp/sqlsugar
参数化 3D 建模（Python）                    ->  cad/freecad、cad/cadquery
搭建 LLM 应用 / RAG                         ->  ai/dify、ai/langchain
本地大模型推理服务                          ->  ai/ollama、ai/vllm
无人机影像做正射/点云                       ->  gis/opendronemap
地形/水文/LiDAR 批量分析                    ->  gis/whitebox-tools、gis/pdal
```

## 维护者

- 新增或修改技能后：`python scripts/build-index.py .` 重建索引，`python -m unittest discover -s tests` 跑脚本回归，`python scripts/validate-skills.py .` 校验，`python scripts/eval-retrieval.py .` 跑检索基线，`python scripts/check-upstream.py . --audit` 核对上游来源（均与 CI 一致）
- 上下文预算：根入口 ≤6000 字符；分类索引 ≤4000 字符；单技能 ≤14000 字符且 ≤500 行；超出必须拆到 `reference/`
- 编写规范：[AUTHORING.md](./AUTHORING.md)
