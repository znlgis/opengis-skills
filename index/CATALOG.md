# 技能总目录

> **生成文件，请勿手工编辑。** 由 `scripts/build-index.py` 从各分类索引与 SKILL.md frontmatter 生成。
> 更新：`python scripts/build-index.py .`；CI 使用 `--check` 校验是否最新。
>
> 技能总数：121（3d 6 · ai 17 · cad 21 · csharp 12 · demos 4 · gis 46 · iot 4 · others 11）。本文件用于浏览与检索兜底，AI 默认不应整篇加载。

## 3d（6）

| 技能 | 简介 | 关键标签 | 路径 |
|------|------|---------|------|
| [supersplat](../3d/supersplat/SKILL.md) | 浏览器端开源 3D 高斯泼溅编辑器（PlayCanvas） | `3d` `gaussian-splatting` `3dgs` `webgl` `webgpu` `typescript` `playcanvas` `editor` | 3d/supersplat/SKILL.md |
| [photo-sphere-viewer](../3d/photo-sphere-viewer/SKILL.md) | JavaScript 360° 全景照片/球体查看器（Three.js 驱动） | `javascript` `typescript` `threejs` `webgl` `3d` `panorama` `360-photo` `virtual-tour` | 3d/photo-sphere-viewer/SKILL.md |
| [ara3d-sdk](../3d/ara3d-sdk/SKILL.md) | 面向 AEC 的高性能 .NET 三维/BIM 库集合（.NET 8） | `3d` `bim` `aec` `dotnet` `csharp` `geometry` `simd` `ifc` `mesh` `gltf` | 3d/ara3d-sdk/SKILL.md |
| [elements](../3d/elements/SKILL.md) | Hypar Elements：纯 C# BIM 编程生成库 | `dotnet` `csharp` `3d` `bim` `aec` `geometry` `ifc` `gltf` `building-elements` `parametric` | 3d/elements/SKILL.md |
| [opencsg-net](../3d/opencsg-net/SKILL.md) | OpenCSG.NET：零依赖 .NET CSG 建模库 | `dotnet` `csharp` `csg` `3d` `geometry` `stl` `modeling` `mesh` | 3d/opencsg-net/SKILL.md |
| [open3d](../3d/open3d/SKILL.md) | Intel 开源 3D 数据处理库（点云/网格） | `3d` `point-cloud` `mesh` `registration` `reconstruction` `visualization` `python` `cpp` `computer-vision` | 3d/open3d/SKILL.md |

## ai（17）

| 技能 | 简介 | 关键标签 | 路径 |
|------|------|---------|------|
| [dify](../ai/dify/SKILL.md) | 开源 LLM 应用开发平台（RAG + 工作流 + Agent） | `llm` `workflow` `rag` `agent` `platform` `docker` `self-hosted` `chatbot` | ai/dify/SKILL.md |
| [langchain](../ai/langchain/SKILL.md) | LLM 应用框架（LCEL + LangGraph Agent） | `llm` `agent` `rag` `lcel` `tool-calling` `langgraph` `python` `framework` | ai/langchain/SKILL.md |
| [llamaindex](../ai/llamaindex/SKILL.md) | 私有数据 RAG/索引框架（Workflow/Agent） | `llm` `rag` `indexing` `query-engine` `chat-engine` `workflows` `agent` `vector-store` `retrieval` `python` | ai/llamaindex/SKILL.md |
| [ollama](../ai/ollama/SKILL.md) | 本地大模型运行与推理（OpenAI 兼容 API） | `llm` `local-inference` `model-serving` `rest-api` `openai-compatible` `modelfile` `gguf` `gpu` `embeddings` | ai/ollama/SKILL.md |
| [huggingface-transformers](../ai/huggingface-transformers/SKILL.md) | HF 模型推理与微调框架（pipeline/Trainer） | `transformers` `huggingface` `pytorch` `llm` `nlp` `fine-tuning` `inference` `embeddings` `model-hub` | ai/huggingface-transformers/SKILL.md |
| [hermes-agent](../ai/hermes-agent/SKILL.md) | 自学习通用型 AI 智能体（终端优先） | `ai` `agent` `self-improving` `memory` `terminal` `mcp` `python` `nous-research` | ai/hermes-agent/SKILL.md |
| [openclaw](../ai/openclaw/SKILL.md) | 多通道个人 AI 助手 Gateway | `ai` `assistant` `gateway` `self-hosted` `multi-channel` `typescript` `agent` | ai/openclaw/SKILL.md |
| [pi](../ai/pi/SKILL.md) | 极简可扩展终端 AI 编码代理（Agent Harness） | `ai` `agent` `coding-agent` `terminal` `llm` `typescript` `extension` `pi` | ai/pi/SKILL.md |
| [opencode](../ai/opencode/SKILL.md) | 模型无关的终端 AI 编码代理（配置即代码） | `ai` `agent` `coding-agent` `llm` `terminal` `tui` `mcp` `opencode` | ai/opencode/SKILL.md |
| [docutranslate](../ai/docutranslate/SKILL.md) | 基于 LLM 的本地多格式文件翻译工具 | `ai` `llm` `translation` `document` `pdf` `mineru` `mcp` `python` `cli` | ai/docutranslate/SKILL.md |
| [oh-my-openagent](../ai/oh-my-openagent/SKILL.md) | OmO 5.x 独立 CLI（senpi 引擎，多模型并行 + AST/LSP 工具） | `ai` `agent` `omo` `opencode` `cli` `orchestration` `migration` | ai/oh-my-openagent/SKILL.md |
| [superpowers-zh](../ai/superpowers-zh/SKILL.md) | 中文 AI 编程方法论 Skills 集合 | `ai` `skill` `methodology` `chinese` `tdd` `code-review` `prompt` `claude-code` | ai/superpowers-zh/SKILL.md |
| [deepseek-harness](../ai/deepseek-harness/SKILL.md) | DeepSeek Harness（dsh）：插件化智能体框架 | `ai` `agent` `deepseek` `cordis` `plugin` `typescript` `python` `harness` `cli` | ai/deepseek-harness/SKILL.md |
| [my-opencode-deepseek-config](../ai/my-opencode-deepseek-config/SKILL.md) | OpenCode × DeepSeek 最优配置（单模型 + 思考档，12 Agent/23 Skill） | `opencode` `deepseek` `agent-config` `prompt-cache` `model-routing` `permissions` `agent` `ai` | ai/my-opencode-deepseek-config/SKILL.md |
| [vllm](../ai/vllm/SKILL.md) | 高吞吐 LLM 推理服务（PagedAttention + OpenAI 兼容 API） | `llm` `inference` `serving` `openai-api` `gpu` `quantization` `python` `cli` | ai/vllm/SKILL.md |
| [crewai](../ai/crewai/SKILL.md) | 角色化多 Agent 协作框架（Agent/Task/Crew/Flows） | `ai` `agent` `multi-agent` `orchestration` `python` `llm` `workflow` `gis` | ai/crewai/SKILL.md |
| [mineru](../ai/mineru/SKILL.md) | 文档解析引擎：PDF/Office → Markdown/JSON（公式表格） | `pdf` `ocr` `document-parsing` `rag` `markdown` `python` `vlm` `cli` `gpu` | ai/mineru/SKILL.md |

## cad（21）

| 技能 | 简介 | 关键标签 | 路径 |
|------|------|---------|------|
| [occt](../cad/occt/SKILL.md) | Open CASCADE Technology 三维几何内核 | `3d` `geometry` `brep` `kernel` `cpp` `step` `iges` `mesh` `pythonocc` | cad/occt/SKILL.md |
| [clipper2](../cad/clipper2/SKILL.md) | 高性能 2D 多边形布尔运算与偏移 | `2d` `geometry` `boolean` `offset` `polygon` `csharp` `cpp` `delphi` | cad/clipper2/SKILL.md |
| [clipper1](../cad/clipper1/SKILL.md) | Clipper 1.x（旧版本，仍广泛使用） | `2d` `geometry` `boolean` `offset` `polygon` `csharp` `python` `cpp` | cad/clipper1/SKILL.md |
| [freecad](../cad/freecad/SKILL.md) | 开源参数化 3D CAD/BIM | `3d` `parametric` `cad` `python` `brep` `step` `cam` `bim` `ifc` `freecad` | cad/freecad/SKILL.md |
| [openscad](../cad/openscad/SKILL.md) | 脚本式 3D CAD（CSG） | `3d` `parametric` `csg` `scripting` `stl` `openscad` `cli` | cad/openscad/SKILL.md |
| [cadquery](../cad/cadquery/SKILL.md) | Python 脚本化参数化 3D CAD | `python` `3d` `parametric` `brep` `step` `stl` `occt` `cad` | cad/cadquery/SKILL.md |
| [solvespace](../cad/solvespace/SKILL.md) | 轻量参数化 2D/3D CAD | `3d` `2d` `parametric` `cad` `constraint-solver` `step` `dxf` `python` | cad/solvespace/SKILL.md |
| [chili3d](../cad/chili3d/SKILL.md) | 纯 Web 3D CAD（Three.js + 自研 chili-wasm/OCCT） | `web` `3d` `typescript` `wasm` `occt` `parametric` `step` `stl` | cad/chili3d/SKILL.md |
| [blender](../cad/blender/SKILL.md) | 开源 3D 创作套件（Python bpy API） | `3d` `blender` `python` `bpy` `geometry-nodes` `gltf` `headless` `addon` `gis` `procedural` | cad/blender/SKILL.md |
| [qcad](../cad/qcad/SKILL.md) | 开源 2D CAD（DXF 编辑器） | `2d` `cad` `dxf` `dwg` `qt` `javascript` `ecmascript` `cli` | cad/qcad/SKILL.md |
| [librecad](../cad/librecad/SKILL.md) | 开源 2D CAD（C++/Qt） | `2d` `cad` `dxf` `dwg` `qt` `cpp` `drafting` `cli` | cad/librecad/SKILL.md |
| [lightcad](../cad/lightcad/SKILL.md) | 国产开源 C# 平台（2D/3D/BIM 设计，可作二次开发底座） | `csharp` `dotnet` `cad` `bim` `2d` `3d` `dwg` `plugin` `architecture` | cad/lightcad/SKILL.md |
| [fy-layout](../cad/fy-layout/SKILL.md) | 施工场地布置插件（LightCAD 二次开发示例） | `2d` `3d` `cad` `dotnet` `csharp` `bim` `construction` `dwg` `dxf` | cad/fy-layout/SKILL.md |
| [design-drawing-svg-md](../cad/design-drawing-svg-md/SKILL.md) | 设计图 SVG+MD 双载体记录（钢结构施工图→可复现图纸描述） | `cad` `svg` `markdown` `pdf` `steel-structure` `drawing` `llm` `workflow` | cad/design-drawing-svg-md/SKILL.md |
| [kicad](../cad/kicad/SKILL.md) | 开源 EDA/PCB 设计套件 | `eda` `pcb` `electronics` `schematic` `gerber` `python` | cad/kicad/SKILL.md |
| [xbim](../cad/xbim/SKILL.md) | .NET BIM/IFC 工具集 | `bim` `ifc` `dotnet` `csharp` `geometry` `occ` `cobie` | cad/xbim/SKILL.md |
| [ifoxcad](../cad/ifoxcad/SKILL.md) | AutoCAD .NET 二次开发框架 | `autocad` `dotnet` `csharp` `cad` `dxf` `dwg` `plugin` | cad/ifoxcad/SKILL.md |
| [lightningcad](../cad/lightningcad/SKILL.md) | 建筑围护深化设计插件（AutoCAD/ZWCAD） | `autocad` `zwcad` `cad` `dotnet` `wpf` `panel-layout` `bim` `envelope` `commercial` `plugin` | cad/lightningcad/SKILL.md |
| [tongwen](../cad/tongwen/SKILL.md) | CAD/BIM 工程图纸无损翻译套件（AutoCAD 2019/2021/2025/2026） | `autocad` `cad` `dwg` `translation` `bim` `i18n` `dotnet` `terminology` `commercial` `plugin` | cad/tongwen/SKILL.md |
| [libredwg](../cad/libredwg/SKILL.md) | 自由 DWG 读写库 | `dwg` `dxf` `cad` `c` `python` `conversion` `cli` | cad/libredwg/SKILL.md |
| [astral3d](../cad/astral3d/SKILL.md) | 工业 3D 可视化与编辑框架 | `web` `3d` `threejs` `vue` `typescript` `visualization` `digital-twin` `bim` | cad/astral3d/SKILL.md |

## csharp（12）

| 技能 | 简介 | 关键标签 | 路径 |
|------|------|---------|------|
| [furion](../csharp/furion/SKILL.md) | .NET 极简企业级 Web 框架 | `dotnet` `webapi` `framework` `dynamic-api` `jwt` `swagger` `dependency-injection` | csharp/furion/SKILL.md |
| [admin-net-backend](../csharp/admin-net-backend/SKILL.md) | Admin.NET 后端（基于 Furion） | `dotnet` `webapi` `rbac` `multitenant` `furion` `sqlsugar` | csharp/admin-net-backend/SKILL.md |
| [admin-net-frontend](../csharp/admin-net-frontend/SKILL.md) | Admin.NET 前端（Vue 3） | `vue` `vue3` `typescript` `element-plus` `vite` `admin` `frontend` | csharp/admin-net-frontend/SKILL.md |
| [sqlsugar](../csharp/sqlsugar/SKILL.md) | 国产高性能多数据库 ORM | `dotnet` `orm` `database` `code-first` `sql` `sqlserver` `multi-database` | csharp/sqlsugar/SKILL.md |
| [sod](../csharp/sod/SKILL.md) | PDF.NET SOD：ORM + SQL-MAP + OQL | `dotnet` `orm` `database` `sql-mapping` `oql` `mybatis-style` `multi-database` | csharp/sod/SKILL.md |
| [npoi](../csharp/npoi/SKILL.md) | .NET Excel/Word 读写 | `dotnet` `excel` `word` `office` `npoi` `xls` `xlsx` | csharp/npoi/SKILL.md |
| [reogrid](../csharp/reogrid/SKILL.md) | .NET 电子表格控件 | `dotnet` `spreadsheet` `winforms` `wpf` `excel` `spreadsheet-control` | csharp/reogrid/SKILL.md |
| [dotnet-reactor](../csharp/dotnet-reactor/SKILL.md) | .NET 商业级混淆/加壳/授权 | `dotnet` `obfuscation` `protection` `licensing` `security` `eziriz` `code-protection` | csharp/dotnet-reactor/SKILL.md |
| [sentry](../csharp/sentry/SKILL.md) | Sentry .NET SDK：错误追踪与性能监控 | `dotnet` `csharp` `error-tracking` `monitoring` `performance` `aspnet-core` `observability` | csharp/sentry/SKILL.md |
| [serilog](../csharp/serilog/SKILL.md) | Serilog：结构化日志（sink/enricher/JSON 输出） | `dotnet` `csharp` `logging` `serilog` `structured-logging` `aspnet-core` `observability` | csharp/serilog/SKILL.md |
| [polly](../csharp/polly/SKILL.md) | Polly：v8 ResiliencePipeline 重试/超时/断路器 | `dotnet` `csharp` `resilience` `polly` `retry` `circuit-breaker` `httpclient` `reliability` | csharp/polly/SKILL.md |
| [hangfire](../csharp/hangfire/SKILL.md) | Hangfire：持久化后台任务与 Cron 调度 | `dotnet` `csharp` `background-jobs` `hangfire` `scheduling` `recurring-jobs` `dashboard` | csharp/hangfire/SKILL.md |

## demos（4）

| 技能 | 简介 | 关键标签 | 路径 |
|------|------|---------|------|
| [map-360-demo](../demos/map-360-demo/SKILL.md) | 360° 全景与 Leaflet 地图双向联动演示（PSV v5） | `vue` `typescript` `vite` `photo-sphere-viewer` `panorama` `leaflet` `virtual-tour` `webgis` `demo` | demos/map-360-demo/SKILL.md |
| [vue3-map-dashboard](../demos/vue3-map-dashboard/SKILL.md) | 天地图 + Element Plus 企业级可视化大屏 | `vue` `javascript` `vite` `element-plus` `dashboard` `tianditu` `visualization` `demo` | demos/vue3-map-dashboard/SKILL.md |
| [ai-water-front](../demos/ai-water-front/SKILL.md) | OpenLayers + Dify AI 助手的智慧水务前端 | `vue` `javascript` `vite` `openlayers` `webmapping` `geojson` `geoserver` `dify` `dashboard` | demos/ai-water-front/SKILL.md |
| [openlayers-vue3-demo](../demos/openlayers-vue3-demo/SKILL.md) | vue3-openlayers 声明式地图 + GeoServer 图层树 | `vue` `typescript` `javascript` `vite` `openlayers` `vue3-openlayers` `webmapping` `geoserver` `wms` `demo` | demos/openlayers-vue3-demo/SKILL.md |

## gis（46）

| 技能 | 简介 | 关键标签 | 路径 |
|------|------|---------|------|
| [gdal](../gis/gdal/SKILL.md) | GDAL 命令行：栅格/矢量处理事实标准 | `gdal` `ogr` `cli` `raster` `vector` `conversion` `reprojection` `gis` `geospatial` | gis/gdal/SKILL.md |
| [gdal-api](../gis/gdal-api/SKILL.md) | GDAL/OGR 编程 API（C/C++/Python/.NET） | `gdal` `api` `python` `cpp` `dotnet` `java` `raster` `vector` `gis` `geospatial` | gis/gdal-api/SKILL.md |
| [qgis-process](../gis/qgis-process/SKILL.md) | QGIS 命令行批处理 | `cli` `qgis` `processing` `raster` `automation` `batch` `ci-cd` `json` `workflow` `shell` | gis/qgis-process/SKILL.md |
| [geopipe-agent](../gis/geopipe-agent/SKILL.md) | AI 原生 GIS 数据流水线（YAML 驱动） | `gis` `agent` `pipeline` `yaml` `qc` `spatial-analysis` `vector` `raster` `geoprocessing` `python` | gis/geopipe-agent/SKILL.md |
| [proj](../gis/proj/SKILL.md) | 坐标转换与投影库（CRS/EPSG，GDAL 底层引擎） | `proj` `crs` `coordinate-transformation` `reprojection` `epsg` `projinfo` `cs2cs` `geodesy` `wkt` `gis` | gis/proj/SKILL.md |
| [grass-gis](../gis/grass-gis/SKILL.md) | 模块化 GIS 栅格/矢量分析套件 | `gis` `raster` `vector` `python` `cli` `headless` `temporal` `automation` `qgis` | gis/grass-gis/SKILL.md |
| [pdal](../gis/pdal/SKILL.md) | 点云数据处理库（LAS/LAZ，点云界 GDAL） | `pdal` `point-cloud` `lidar` `las` `laz` `pipeline` `dem` `gis` `geospatial` | gis/pdal/SKILL.md |
| [opendronemap](../gis/opendronemap/SKILL.md) | 无人机影像摄影测量全流程：正射/DSM/点云/3D Tiles | `photogrammetry` `drone` `orthophoto` `point-cloud` `dsm` `dtm` `3d-tiles` `webodm` `docker` `gis` | gis/opendronemap/SKILL.md |
| [stac-cog-titiler](../gis/stac-cog-titiler/SKILL.md) | 影像云原生全链路：STAC 编目 + COG 存储 + TiTiler 出图 | `stac` `cog` `titiler` `raster` `cloud-native` `geotiff` `fastapi` `object-storage` `mosaicjson` `imagery` | gis/stac-cog-titiler/SKILL.md |
| [whitebox-tools](../gis/whitebox-tools/SKILL.md) | Rust 地形/水文/LiDAR 分析引擎（CLI + Python） | `geospatial` `raster` `terrain-analysis` `hydrology` `lidar` `dem` `command-line` `python` `rust` `geoprocessing` | gis/whitebox-tools/SKILL.md |
| [postgis](../gis/postgis/SKILL.md) | PostgreSQL 空间数据库扩展 | `postgresql` `database` `sql` `spatial` `geometry` `geography` `raster` `vector` `wkt` `wkb` | gis/postgis/SKILL.md |
| [duckdb-spatial](../gis/duckdb-spatial/SKILL.md) | DuckDB 空间扩展：列式库做空间 SQL 与 GeoParquet | `duckdb` `sql` `python` `spatial` `geospatial` `extension` `vector` `geoparquet` `analysis` `cli` | gis/duckdb-spatial/SKILL.md |
| [spatialite](../gis/spatialite/SKILL.md) | SQLite 空间扩展：单文件空间数据库、RTree 索引 | `spatialite` `sqlite` `sql` `gis` `spatial` `geospatial` `python` `vector` `gpkg` `command-line` | gis/spatialite/SKILL.md |
| [jts](../gis/jts/SKILL.md) | Java Topology Suite 几何引擎 | `java` `geometry` `topology` `spatial` `de9im` `wkt` `wkb` `geojson` `gis` | gis/jts/SKILL.md |
| [geometry-api-java](../gis/geometry-api-java/SKILL.md) | Esri Geometry API for Java | `java` `geometry` `esri` `spatial` `wkt` `wkb` `geojson` `geodesic` | gis/geometry-api-java/SKILL.md |
| [geometry-api-net](../gis/geometry-api-net/SKILL.md) | Esri Geometry API for .NET | `dotnet` `geometry` `esri` `spatial` `wkt` `wkb` `geojson` `geodesic` `csharp` | gis/geometry-api-net/SKILL.md |
| [shapely](../gis/shapely/SKILL.md) | Python 几何对象与运算 | `python` `geometry` `geos` `wkt` `wkb` `geojson` `spatial` `numpy` | gis/shapely/SKILL.md |
| [geos](../gis/geos/SKILL.md) | C/C++ 几何引擎：PostGIS/QGIS/Shapely 的几何内核 | `c` `cpp` `geometry` `topology` `overlay` `postgis` `shapely` `gis` | gis/geos/SKILL.md |
| [geopandas](../gis/geopandas/SKILL.md) | Python 矢量空间数据处理 | `python` `pandas` `vector` `geometry` `geodataframe` `spatial-analysis` `io` `visualization` | gis/geopandas/SKILL.md |
| [city2graph](../gis/city2graph/SKILL.md) | Python 城市与空间网络图构建与分析 | `python` `geospatial` `graph` `urban-analytics` `gtfs` `overture-maps` `network-analysis` `gnn` `pytorch-geometric` `morphology` | gis/city2graph/SKILL.md |
| [geoserver](../gis/geoserver/SKILL.md) | 开源地图服务器（WMS/WFS/WMTS/WCS） | `java` `server` `wms` `wfs` `wmts` `wcs` `wps` `ogc` `map` `web` | gis/geoserver/SKILL.md |
| [geoserver-rest-api](../gis/geoserver-rest-api/SKILL.md) | GeoServer REST API 自动化管理 | `rest` `api` `http` `server` `wms` `wfs` `automation` `curl` `geoserver` `json` | gis/geoserver-rest-api/SKILL.md |
| [geoserver-cloud](../gis/geoserver-cloud/SKILL.md) | GeoServer 云原生微服务架构 | `java` `server` `wms` `wfs` `wmts` `cloud` `kubernetes` `docker` `microservices` `spring-cloud` | gis/geoserver-cloud/SKILL.md |
| [mapserver](../gis/mapserver/SKILL.md) | C 语言 OGC 地图服务引擎（mapfile 驱动） | `c` `server` `wms` `wfs` `wcs` `ogc` `mapfile` `cgi` `web` | gis/mapserver/SKILL.md |
| [qgis-server](../gis/qgis-server/SKILL.md) | QGIS 项目直发 OGC 服务的服务端组件 | `qgis` `server` `wms` `wfs` `wmts` `ogc` `fcgi` `map` `web` | gis/qgis-server/SKILL.md |
| [pyqgis](../gis/pyqgis/SKILL.md) | QGIS Python 二次开发 | `python` `qgis` `gis` `processing` `vector` `raster` `rendering` `plugin` | gis/pyqgis/SKILL.md |
| [cesiumjs](../gis/cesiumjs/SKILL.md) | 高性能 3D 地球可视化 | `javascript` `webgl` `3d` `3d-tiles` `gltf` `earth` `map` `web` `visualization` | gis/cesiumjs/SKILL.md |
| [openlayers](../gis/openlayers/SKILL.md) | 高性能 Web 2D 地图库 | `javascript` `web` `2d` `map` `wms` `wmts` `vector-tiles` `geojson` `drawing` | gis/openlayers/SKILL.md |
| [leaflet](../gis/leaflet/SKILL.md) | 轻量级移动端 Web 2D 地图库 | `javascript` `web` `2d` `map` `geojson` `tile-layer` `markers` `plugins` `vue` `react` | gis/leaflet/SKILL.md |
| [mapbox-gl-js](../gis/mapbox-gl-js/SKILL.md) | WebGL 矢量瓦片地图库（需 access token） | `javascript` `web` `map` `vector-tiles` `webgl` `3d-terrain` `data-driven-styling` `style-spec` `access-token` | gis/mapbox-gl-js/SKILL.md |
| [maplibre-gl-js](../gis/maplibre-gl-js/SKILL.md) | 开源矢量瓦片 WebGL 地图（Mapbox GL JS 的 BSD 分支，免 token） | `javascript` `web` `map` `vector-tiles` `webgl` `style-spec` `expressions` `pmtiles` `terrain` `open-source` | gis/maplibre-gl-js/SKILL.md |
| [maplibre-native](../gis/maplibre-native/SKILL.md) | C++ 跨平台原生矢量渲染引擎（Android/iOS/桌面/Node） | `cpp` `android` `ios` `macos` `linux` `nodejs` `vector-tiles` `opengl` `metal` `offline` | gis/maplibre-native/SKILL.md |
| [deck-gl](../gis/deck-gl/SKILL.md) | GPU 大规模地理数据可视化框架 | `javascript` `web` `webgl` `webgpu` `data-visualization` `geospatial` `map-layers` `aggregation` `maplibre` `mapbox` | gis/deck-gl/SKILL.md |
| [kepler-gl](../gis/kepler-gl/SKILL.md) | React/Redux 地理数据可视化应用与组件库 | `javascript` `react` `redux` `webgl` `geospatial` `data-visualization` `map-layers` `jupyter` `python` `maplibre` | gis/kepler-gl/SKILL.md |
| [nettopologysuite](../gis/nettopologysuite/SKILL.md) | JTS 的 .NET 移植 | `dotnet` `csharp` `geometry` `spatial` `wkt` `wkb` `geojson` `ef-core` `npgsql` | gis/nettopologysuite/SKILL.md |
| [sharpmap](../gis/sharpmap/SKILL.md) | .NET WinForms/Web 地图渲染库 | `dotnet` `csharp` `2d` `map` `rendering` `wms` `shapefile` `postgis` `winforms` | gis/sharpmap/SKILL.md |
| [mapsui](../gis/mapsui/SKILL.md) | .NET 跨平台地图控件 | `dotnet` `csharp` `map` `wpf` `maui` `avalonia` `blazor` `skia` `wms` `tiles` | gis/mapsui/SKILL.md |
| [projnet4geoapi](../gis/projnet4geoapi/SKILL.md) | .NET 坐标参考系与投影引擎（NuGet ProjNet 2.x） | `dotnet` `csharp` `coordinate-systems` `projection` `epsg` `wkt` `geospatial` `netstandard` `sharpmap` | gis/projnet4geoapi/SKILL.md |
| [brutile](../gis/brutile/SKILL.md) | .NET 瓦片访问库（HTTP 瓦片源 + MBTiles 离线） | `dotnet` `csharp` `tiles` `tms` `wmts` `mbtiles` `openstreetmap` `webmapping` `http` | gis/brutile/SKILL.md |
| [opengis-daf](../gis/opengis-daf/SKILL.md) | 方案驱动 GIS 分析与质检框架（.NET 10 / C# 14） | `gis` `csharp` `dotnet` `spatial-analysis` `data-quality` `geojson` `shapefile` `postgis` `vector` `pipeline` | gis/opengis-daf/SKILL.md |
| [geolibre](../gis/geolibre/SKILL.md) | 云原生 GIS 应用：浏览器/桌面/Notebook/MCP 四种形态 | `geolibre` `gis` `python` `jupyter` `mcp` `duckdb` `docker` `webgis` `tauri` `geospatial` | gis/geolibre/SKILL.md |
| [geonode](../gis/geonode/SKILL.md) | 地理空间 CMS：Django + GeoServer + PostGIS 数据门户 | `geonode` `gis` `django` `python` `docker` `postgis` `geoserver` `rest-api` `metadata` `webgis` | gis/geonode/SKILL.md |
| [opengis-all](../gis/opengis-all/SKILL.md) | 一站式 GIS 全流程索引 | `gis` `entrypoint` `workflow` `fullstack` `gdal` `qgis` `geoserver` `pyqgis` `tutorial` | gis/opengis-all/SKILL.md |
| [geotools](../gis/geotools/SKILL.md) | Java GIS 工具集 | `java` `gis` `ogc` `wms` `wfs` `vector` `raster` `crs` `rendering` `jts` | gis/geotools/SKILL.md |
| [opengis-utils-for-java](../gis/opengis-utils-for-java/SKILL.md) | OpenGIS Java 实用工具集 | `java` `gis` `geotools` `jts` `gdal` `geometry` `vector` `crs` `cgcs2000` | gis/opengis-utils-for-java/SKILL.md |
| [opengis-utils-for-net](../gis/opengis-utils-for-net/SKILL.md) | OpenGIS .NET 实用工具集 | `dotnet` `csharp` `gdal` `ogr` `geometry` `vector` `crs` `cgcs2000` | gis/opengis-utils-for-net/SKILL.md |

## iot（4）

| 技能 | 简介 | 关键标签 | 路径 |
|------|------|---------|------|
| [ke3036-keyes-pico](../iot/ke3036-keyes-pico/SKILL.md) | Keyes Raspberry Pi Pico 学习套件 | `micropython` `rp2040` `sensor` `iot` `pico` | iot/ke3036-keyes-pico/SKILL.md |
| [node-red](../iot/node-red/SKILL.md) | 低代码物联网数据流编排（MQTT/HTTP） | `node-red` `iot` `low-code` `mqtt` `flow-programming` `javascript` `dashboard` `automation` `http-api` | iot/node-red/SKILL.md |
| [home-assistant](../iot/home-assistant/SKILL.md) | 本地优先家居自动化平台（YAML 自动化 + REST/WebSocket） | `home-assistant` `iot` `automation` `smart-home` `yaml` `rest-api` `websocket` `docker` `python` `mqtt` | iot/home-assistant/SKILL.md |
| [esphome](../iot/esphome/SKILL.md) | YAML 生成 ESP32/ESP8266 固件，OTA 与原生 API | `esphome` `iot` `esp32` `esp8266` `yaml` `firmware` `home-assistant` `ota` `mqtt` `microcontrollers` | iot/esphome/SKILL.md |

## others（11）

| 技能 | 简介 | 关键标签 | 路径 |
|------|------|---------|------|
| [go](../others/go/SKILL.md) | Go 语言核心语法与工程实践 | `go` `golang` `backend` `concurrency` `cloud-native` `compiled` `static-typed` `server` `cli` | others/go/SKILL.md |
| [robotgo](../others/robotgo/SKILL.md) | Go 跨平台桌面自动化（RPA）库 | `go` `golang` `rpa` `automation` `desktop` `screen-capture` `mouse` `keyboard` `clipboard` `gui` | others/robotgo/SKILL.md |
| [robotgo-flow](../others/robotgo-flow/SKILL.md) | 基于 robotgo 的 YAML 驱动 Windows RPA 框架 | `go` `golang` `rpa` `automation` `desktop` `windows` `yaml` `image-matching` `workflow` `wpf` | others/robotgo-flow/SKILL.md |
| [billionmail](../others/billionmail/SKILL.md) | 自托管邮件营销与事务邮件平台 | `email` `smtp` `self-hosted` `newsletter` `marketing` `postfix` `docker` `devops` | others/billionmail/SKILL.md |
| [ruoyi-cloud](../others/ruoyi-cloud/SKILL.md) | 若依微服务版 Java 后台脚手架 | `java` `spring-cloud` `microservices` `rbac` `nacos` `sentinel` `seata` `vue` | others/ruoyi-cloud/SKILL.md |
| [acme-sh](../others/acme-sh/SKILL.md) | 纯 Shell 的 ACME 客户端，自动签发/续期 SSL 证书 | `ssl` `tls` `acme` `lets-encrypt` `shell` `certificate` `devops` `automation` | others/acme-sh/SKILL.md |
| [chags](../others/chags/SKILL.md) | 中国历史典故儿童游戏合集（Vue3 + Phaser，中英双语） | `vue` `typescript` `phaser` `game` `education` `i18n` `vite` `pnpm` | others/chags/SKILL.md |
| [docker-compose](../others/docker-compose/SKILL.md) | 声明式多容器 Docker 编排（compose.yaml） | `docker` `docker-compose` `containers` `orchestration` `yaml` `devops` `deployment` `healthcheck` `profiles` | others/docker-compose/SKILL.md |
| [bamboobuddy](../others/bamboobuddy/SKILL.md) | 儿童日常养成游戏（pnpm workspace + Vue3 + Phaser） | `vue` `typescript` `phaser` `game` `education` `pnpm` `vite` `pwa` | others/bamboobuddy/SKILL.md |
| [ffmpeg](../others/ffmpeg/SKILL.md) | 音视频转码、切片与帧提取（RTSP/HLS/抽帧） | `ffmpeg` `video` `transcode` `hls` `rtsp` `gis` `cli` | others/ffmpeg/SKILL.md |
| [mathmindforge](../others/mathmindforge/SKILL.md) | 数思工坊：数学思维闯关游戏（Vue3 + Phaser，20 关 6 模板） | `vue` `typescript` `phaser` `game` `education` `pnpm` `vite` `vitest` `zod` | others/mathmindforge/SKILL.md |

