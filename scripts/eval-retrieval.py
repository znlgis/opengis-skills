#!/usr/bin/env python3
"""Offline retrieval benchmark for scripts/find-skill.py.

The benchmark is a fixed list of real user requests: one or more per skill in
the library, plus out-of-scope requests that must be rejected instead of
returning a plausible-looking neighbour. It measures what the skill router
actually promises:

  * top-1 accuracy  - the first hit is an accepted skill
  * top-3 recall    - an accepted skill appears in the first three hits
  * rejection rate  - out-of-scope requests return no hit at all
  * injected chars  - the rendered search output the caller would paste

Everything is local and deterministic: no network, no randomness, no clock.
CI runs this after validate-skills.py and fails when a threshold drops.

Usage:
    python scripts/eval-retrieval.py .
    python scripts/eval-retrieval.py . --json
    python scripts/eval-retrieval.py . --verbose   # list every miss
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import sys
from pathlib import Path

# Loading find-skill.py must not leave a __pycache__ artifact in the repository.
sys.dont_write_bytecode = True

TOP1_TARGET = 0.90
TOP3_TARGET = 0.97
REJECT_TARGET = 0.80
CHARS_BUDGET = 400

# (query, accepted skill paths). The accepted set lists every skill that a human
# reviewer would accept as a correct first answer; near-duplicates are included
# together so the benchmark measures routing, not arbitrary tie-breaking.
POSITIVE = [
    ("高斯泼溅编辑器 浏览器", ["3d/supersplat"]),
    ("全景照片 360 查看器", ["3d/photo-sphere-viewer"]),
    (".NET 三维 BIM 库 AEC", ["3d/ara3d-sdk"]),
    ("纯 C# 生成建筑构件 BIM", ["3d/elements"]),
    (".NET CSG 实体建模 库", ["3d/opencsg-net"]),
    ("点云网格重建 python", ["3d/open3d"]),
    ("点云配准 registration", ["3d/open3d"]),
    ("搭一个 RAG 聊天机器人平台", ["ai/dify"]),
    ("dify 工作流 API", ["ai/dify"]),
    ("LCEL 链式调用 工具 agent", ["ai/langchain"]),
    ("LangGraph 状态机", ["ai/langchain"]),
    ("私有数据向量索引 RAG 框架", ["ai/llamaindex"]),
    ("本地跑大模型 显存 量化", ["ai/ollama"]),
    ("ollama 拉模型 起 API", ["ai/ollama"]),
    ("微调 HuggingFace 模型 Trainer", ["ai/huggingface-transformers"]),
    ("transformers pipeline 推理", ["ai/huggingface-transformers"]),
    ("自学习智能体 终端 记忆", ["ai/hermes-agent"]),
    ("多渠道 AI 助手 网关", ["ai/openclaw"]),
    ("极简终端编码代理 扩展", ["ai/pi"]),
    ("opencode 配置 权限 agent", ["ai/opencode", "ai/my-opencode-deepseek-config"]),
    ("PDF 文档翻译 保留格式", ["ai/docutranslate"]),
    ("OmO 多模型并行 CLI", ["ai/oh-my-openagent"]),
    ("中文 AI 编程方法论 skills", ["ai/superpowers-zh"]),
    ("dsh 插件开发 智能体框架", ["ai/deepseek-harness"]),
    ("OpenCode DeepSeek 模型路由 思考档", ["ai/my-opencode-deepseek-config"]),
    ("高吞吐推理服务 PagedAttention", ["ai/vllm"]),
    ("多 agent 角色协作 task crew", ["ai/crewai"]),
    ("PDF 转 markdown 公式 表格 解析", ["ai/mineru"]),
    ("扫描件 PDF 解析 出 markdown", ["ai/mineru"]),
    ("OpenCASCADE 几何内核 brep", ["cad/occt"]),
    ("2D 多边形布尔运算 偏移", ["cad/clipper2", "cad/clipper1"]),
    ("多边形裁剪 旧版 Clipper 1", ["cad/clipper1"]),
    ("参数化 CAD 建模 python 脚本", ["cad/freecad", "cad/cadquery"]),
    ("脚本建模 CSG 生成 STL", ["cad/openscad"]),
    ("cadquery 建模 导出 step", ["cad/cadquery"]),
    ("参数化约束求解 草图", ["cad/solvespace"]),
    ("浏览器里做 3D CAD wasm", ["cad/chili3d"]),
    ("blender python bpy 批量导出", ["cad/blender"]),
    ("DXF 编辑器 开源 2D CAD", ["cad/qcad", "cad/librecad"]),
    ("LibreCAD 绘图 开源", ["cad/librecad"]),
    ("国产 C# BIM 平台 二次开发", ["cad/lightcad"]),
    ("施工场地布置 插件", ["cad/fy-layout"]),
    ("钢结构施工图 svg 描述", ["cad/design-drawing-svg-md"]),
    ("PCB 原理图 gerber 输出", ["cad/kicad"]),
    ("IFC 模型 读取 .NET", ["cad/xbim"]),
    ("AutoCAD .NET 插件框架", ["cad/ifoxcad", "cad/lightningcad"]),
    ("建筑围护 深化设计 排版", ["cad/lightningcad"]),
    ("CAD 图纸 中英 翻译", ["cad/tongwen"]),
    ("读取 DWG 文件 库", ["cad/libredwg"]),
    ("工业 3D 可视化 数字孪生", ["cad/astral3d"]),
    (".NET 动态 API JWT 框架", ["csharp/furion"]),
    ("Admin.NET 后端 多租户 RBAC", ["csharp/admin-net-backend"]),
    ("Admin.NET 前端 vue3 权限", ["csharp/admin-net-frontend"]),
    ("SqlSugar ORM 多数据库", ["csharp/sqlsugar"]),
    ("SOD OQL SQL-MAP", ["csharp/sod"]),
    (".NET 导出 Excel 单元格样式", ["csharp/npoi"]),
    ("WinForms 电子表格控件", ["csharp/reogrid"]),
    (".NET 代码混淆 加壳 授权", ["csharp/dotnet-reactor"]),
    ("Sentry 错误追踪 .NET", ["csharp/sentry"]),
    ("Serilog 结构化日志 文件 sink", ["csharp/serilog"]),
    ("Polly 重试 断路器 httpclient", ["csharp/polly"]),
    ("Hangfire 定时任务 Cron 仪表盘", ["csharp/hangfire"]),
    ("全景地图联动 演示", ["demos/map-360-demo"]),
    ("天地图 大屏 Element Plus", ["demos/vue3-map-dashboard"]),
    ("OpenLayers Dify 智慧水务", ["demos/ai-water-front"]),
    ("vue3-openlayers 图层树", ["demos/openlayers-vue3-demo"]),
    ("shapefile 转 geojson 命令行", ["gis/gdal"]),
    ("tif 影像 裁剪 重投影", ["gis/gdal"]),
    ("gdal_translate 切片", ["gis/gdal"]),
    ("ogr2ogr 转换 KML", ["gis/gdal"]),
    ("gdal python API 读写栅格", ["gis/gdal-api"]),
    ("gdal-config 编译 链接 C++", ["gis/gdal-api"]),
    ("qgis_process 批处理 无界面", ["gis/qgis-process"]),
    ("YAML 定义 GIS 处理流程", ["gis/geopipe-agent"]),
    ("EPSG 坐标转换 cs2cs", ["gis/proj"]),
    ("grass 水文分析 命令行", ["gis/grass-gis"]),
    ("LAS 点云 抽稀 分类", ["gis/pdal"]),
    ("点云地面滤波 生成 DEM", ["gis/pdal"]),
    ("无人机影像 正射影像 空三", ["gis/opendronemap"]),
    ("COG 瓦片服务 STAC 编目", ["gis/stac-cog-titiler"]),
    ("填洼 汇流累积量 地形分析", ["gis/whitebox-tools"]),
    ("postgres 空间查询 ST_Intersects", ["gis/postgis"]),
    ("建 GiST 空间索引", ["gis/postgis"]),
    ("duckdb 空间 SQL geoparquet", ["gis/duckdb-spatial"]),
    ("sqlite 空间数据库 单文件", ["gis/spatialite"]),
    ("Java 几何拓扑运算 JTS", ["gis/jts"]),
    ("JTS TopologyException 自相交", ["gis/jts"]),
    ("Esri Java 几何库", ["gis/geometry-api-java"]),
    ("Esri .NET 几何库", ["gis/geometry-api-net"]),
    ("shapely 缓冲 相交 python", ["gis/shapely"]),
    ("WKT 转 geometry python", ["gis/shapely"]),
    ("GEOS C++ 几何内核", ["gis/geos"]),
    ("geopandas 空间连接 叠加分析", ["gis/geopandas"]),
    ("统计每个区县 点数", ["gis/geopandas"]),
    ("城市路网图 分析 python", ["gis/city2graph"]),
    ("发布 WMS 服务 geoserver", ["gis/geoserver"]),
    ("geoserver REST 自动建图层", ["gis/geoserver-rest-api"]),
    ("geoserver 微服务 k8s", ["gis/geoserver-cloud"]),
    ("mapfile 配置 WFS 服务", ["gis/mapserver"]),
    ("QGIS 项目 发布 WMS fcgi", ["gis/qgis-server"]),
    ("pyqgis 脚本 加载图层", ["gis/pyqgis"]),
    ("QGIS 里跑处理算法 python", ["gis/pyqgis", "gis/qgis-process"]),
    ("cesium 3D 地球 3dtiles 黑屏", ["gis/cesiumjs"]),
    ("openlayers 加载 wmts 图层", ["gis/openlayers"]),
    ("leaflet 地图 打点 marker", ["gis/leaflet"]),
    ("mapbox token 401 矢量瓦片", ["gis/mapbox-gl-js"]),
    ("maplibre 免 token 矢量瓦片", ["gis/maplibre-gl-js"]),
    ("PMTiles 地形 样式表达式", ["gis/maplibre-gl-js"]),
    ("安卓 原生 矢量地图渲染", ["gis/maplibre-native"]),
    ("deck.gl 大规模点渲染 聚合", ["gis/deck-gl"]),
    ("kepler.gl react 地理可视化", ["gis/kepler-gl"]),
    (".NET 几何运算 NTS 点在面内", ["gis/nettopologysuite"]),
    ("WinForms 地图渲染 GDI", ["gis/sharpmap"]),
    (".NET MAUI 地图控件", ["gis/mapsui"]),
    (".NET 坐标转换 ProjNet EPSG", ["gis/projnet4geoapi"]),
    (".NET 瓦片 MBTiles 离线底图", ["gis/brutile"]),
    ("JSON 方案 GIS 质检 流水线", ["gis/opengis-daf"]),
    ("geolibre notebook 里画地图", ["gis/geolibre"]),
    ("GeoNode 上传数据集 门户", ["gis/geonode"]),
    ("GIS 数据到发布 全流程 索引", ["gis/opengis-all"]),
    ("geotools 渲染 png 样式", ["gis/geotools"]),
    ("Java 图层读写 工具类 CGCS2000", ["gis/opengis-utils-for-java"]),
    ("C# 读取 shapefile 工具库", ["gis/opengis-utils-for-net"]),
    ("pico micropython 传感器套件", ["iot/ke3036-keyes-pico"]),
    ("node-red mqtt 拖拽 数据流", ["iot/node-red"]),
    ("home assistant 自动化 yaml", ["iot/home-assistant"]),
    ("esp32 固件 yaml OTA", ["iot/esphome"]),
    ("go 并发 goroutine 工程实践", ["others/go"]),
    ("go 桌面自动化 鼠标键盘 RPA", ["others/robotgo"]),
    ("YAML 驱动 RPA 流程 windows", ["others/robotgo-flow"]),
    ("自建邮件营销平台 事务邮件", ["others/billionmail"]),
    ("若依微服务 后台管理", ["others/ruoyi-cloud"]),
    ("自动续期 let's encrypt 证书", ["others/acme-sh"]),
    ("历史典故 儿童游戏", ["others/chags"]),
    ("compose.yaml 多容器编排 healthcheck", ["others/docker-compose"]),
    ("儿童习惯养成 小游戏", ["others/bamboobuddy"]),
    ("rtsp 拉流 转 hls 抽帧", ["others/ffmpeg"]),
    ("数学思维 闯关游戏", ["others/mathmindforge"]),
    ("面 叠加 求并集 GeoJSON", ["gis/shapely", "gis/geopandas"]),
    ("栅格 NDVI 计算", ["gis/gdal"]),
    ("docker 装 gdal 镜像", ["gis/gdal", "gis/gdal-api"]),
    ("QGIS 插件开发 python", ["gis/pyqgis"]),
    ("WMS 白屏 空白 GetMap", ["gis/geoserver", "gis/mapserver", "gis/qgis-server"]),
    ("postgis 建表 geometry 列", ["gis/postgis"]),
    ("DuckDB 读 parquet 空间连接", ["gis/duckdb-spatial"]),
    ("空间索引 RTree sqlite", ["gis/spatialite"]),
    ("cesium ion token 配置", ["gis/cesiumjs"]),
    ("h3 六边形 聚合 可视化", ["gis/deck-gl", "gis/kepler-gl"]),
    ("kepler 加载 csv 图层", ["gis/kepler-gl"]),
    (".NET 跨平台 地图 控件 MAUI Avalonia", ["gis/mapsui"]),
    ("SharpMap 输出图片 空白", ["gis/sharpmap"]),
    ("brutile 取瓦片 视口", ["gis/brutile"]),
    ("opengis-daf validate 报错", ["gis/opengis-daf"]),
    ("geolibre docker 部署", ["gis/geolibre"]),
    ("geonode docker compose 502", ["gis/geonode"]),
    ("geotools CQL 过滤", ["gis/geotools"]),
    ("furion 动态 api 路由", ["csharp/furion"]),
    ("sqlsugar code first 迁移", ["csharp/sqlsugar"]),
    ("excel 合并单元格 npoi", ["csharp/npoi"]),
    ("hangfire recurring job", ["csharp/hangfire"]),
    ("serilog 输出 json 控制台", ["csharp/serilog"]),
    ("sentry 性能事务 采样", ["csharp/sentry"]),
    ("polly 超时 熔断 v8", ["csharp/polly"]),
    ("docker compose profiles 多环境", ["others/docker-compose"]),
    ("ffmpeg 视频截图 加水印", ["others/ffmpeg"]),
    ("acme.sh nginx 证书", ["others/acme-sh"]),
    ("node-red 接收 mqtt 存数据库", ["iot/node-red"]),
    ("esphome ota 升级失败", ["iot/esphome"]),
    ("home assistant 自动化 触发器", ["iot/home-assistant"]),
    ("pico w 连 wifi micropython", ["iot/ke3036-keyes-pico"]),
    ("blender 批量导出 glb", ["cad/blender"]),
    ("kicad 生成 gerber 文件", ["cad/kicad"]),
    ("freecad 脚本 拉伸体", ["cad/freecad"]),
    ("openscad 建模 导出 stl", ["cad/openscad"]),
    ("dwg 解析 用 python", ["cad/libredwg"]),
    ("IFC 转 gltf", ["cad/xbim", "3d/ara3d-sdk", "3d/elements"]),
    ("网页面板 全景漫游", ["3d/photo-sphere-viewer", "demos/map-360-demo"]),
    ("3d 高斯 训练结果 编辑", ["3d/supersplat"]),
    ("WMS 服务 用什么 发布", ["gis/geoserver", "gis/mapserver", "gis/qgis-server"]),
    ("坐标系 七参数 转换", ["gis/opengis-utils-for-net", "gis/opengis-utils-for-java", "gis/proj"]),
    ('gdal 影像重投影 tif', ['gis/gdal']),
    ('qgis 无界面 批量 buffer', ['gis/qgis-process', 'gis/pyqgis']),
    ('postgis 空间连接 ST_Intersects 建索引', ['gis/postgis']),
    ('geoserver 发布 矢量瓦片 MVT', ['gis/geoserver']),
    ('openlayers 画多边形 交互', ['gis/openlayers']),
    ('leaflet 标记聚合', ['gis/leaflet']),
    ('cesium 加载 gltf 模型', ['gis/cesiumjs']),
    ('geopandas 读 parquet 文件', ['gis/geopandas']),
    ('shapely 判断点是否在面内', ['gis/shapely']),
    ('geotools 读取 shapefile 文件', ['gis/geotools']),
    ('jts 计算两个面相交', ['gis/jts']),
    ('duckdb 读取 geojson 表', ['gis/duckdb-spatial']),
    ('qgis server 发布 wfs 服务', ['gis/qgis-server']),
    ('geoserver rest 创建 workspace', ['gis/geoserver-rest-api']),
    ('maplibre native android 集成', ['gis/maplibre-native']),
    ('deck.gl 点位聚合 hexagon', ['gis/deck-gl']),
    ('npoi 写 excel 文件流', ['csharp/npoi']),
    ('sqlsugar 分页查询 多表', ['csharp/sqlsugar']),
    ('polly 重试策略 退避', ['csharp/polly']),
    ('hangfire 后台任务 持久化', ['csharp/hangfire']),
    ('serilog 写日志到文件 滚动', ['csharp/serilog']),
    ('dotnet 代码保护 混淆', ['csharp/dotnet-reactor']),
    ('langchain agent tool 调用', ['ai/langchain']),
    ('llamaindex 文档检索 查询引擎', ['ai/llamaindex']),
    ('vllm 部署 模型 openai 接口', ['ai/vllm']),
    ('ollama 拉取 llama 模型', ['ai/ollama']),
    ('dify 知识库 工作流 编排', ['ai/dify']),
    ('mineru pdf 表格识别 输出 markdown', ['ai/mineru']),
    ('blender python 脚本 渲染 动画', ['cad/blender']),
    ('freecad 创建 立方体 导出 stl', ['cad/freecad']),
    ('kicad pcb 导出 gerber', ['cad/kicad']),
    ('libredwg 读取 dwg 文件', ['cad/libredwg']),
    ('openscad 参数化 模型 导出 stl', ['cad/openscad']),
    ('supersplat 高斯 泼溅 编辑器 导出', ['3d/supersplat']),
    ('open3d 点云 读取 ply', ['3d/open3d']),
    ('esphome yaml 配置 传感器', ['iot/esphome']),
    ('node-red mqtt 节点 流程', ['iot/node-red']),
    ('home assistant 自动化 触发 条件', ['iot/home-assistant']),
    ('acme.sh 自动 续签 nginx 证书', ['others/acme-sh']),
    ('ffmpeg 提取 音频 mp3', ['others/ffmpeg']),
    ('docker compose 部署 服务 依赖', ['others/docker-compose']),
    ('ruoyi cloud 微服务 启动', ['others/ruoyi-cloud']),
    ('robotgo 鼠标 点击 键盘 输入', ['others/robotgo']),
    ('mathmindforge 数学 闯关', ['others/mathmindforge']),
    ('bamboobuddy 儿童 习惯 养成', ['others/bamboobuddy']),
    ('chags 历史 典故 游戏', ['others/chags']),
]

NEGATIVE = [
    "kafka 消息队列 消费组",
    "ROS2 机器人 导航",
    "TensorFlow 训练 自定义层",
    "Unity 3D 游戏 物理引擎",
    "Elasticsearch 全文检索 分片",
    "MongoDB 文档数据库 索引",
    "Terraform 管理 云资源",
    "SwiftUI iOS 界面开发",
    "Kotlin 协程 Android",
    "React Native 跨端打包",
    "Redis 缓存 持久化",
    "Nginx 反向代理 配置",
    "GraphQL 网关 schema",
    "gRPC 服务 proto 定义",
    "Webpack 分包 优化",
    "Flutter 状态管理",
    "SolidWorks 装配体 建模",
    "Ansys 有限元 仿真",
    "MATLAB 信号处理",
    "Oracle 数据库 表空间",
    'Kubernetes Operator 自定义资源',
    'Rust 异步 运行时 tokio',
    'Figma 设计 插件 开发',
    'Salesforce Apex 触发器',
    'MySQL 主从 复制 延迟',
    'Prometheus Grafana 监控 告警',
    'Selenium 浏览器 自动化 测试',
    "Excel VBA 宏 自动化",
]


def skill_key(path):
    """gis/gdal/SKILL.md -> gis/gdal."""
    return path[:-len("/SKILL.md")] if path.endswith("/SKILL.md") else path


def load_find_skill(root):
    path = root / "scripts" / "find-skill.py"
    spec = importlib.util.spec_from_file_location("find_skill", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def evaluate(root):
    module = load_find_skill(root)
    entries = module.load_entries(root)
    if entries is None:
        raise SystemExit("index/skills.json is missing (run: python scripts/build-index.py .)")
    known = {skill_key(entry["path"]) for entry in entries}

    top1 = top3 = empty = 0
    chars = []
    misses = []
    for query, accepted in POSITIVE:
        wanted = set(accepted)
        unknown = wanted - known
        if unknown:
            raise SystemExit("benchmark references unknown skills: " + ", ".join(sorted(unknown)))
        results = module.search(entries, query)
        paths = [skill_key(entry["path"]) for entry, _score, _coverage, _matched in results]
        if not paths:
            empty += 1
            misses.append((query, "no hit"))
            continue
        if paths[0] in wanted:
            top1 += 1
        if wanted & set(paths[:3]):
            top3 += 1
        else:
            misses.append((query, "top3=" + ", ".join(paths[:3])))
        chars.append(len(module.render(results, query, module.DEFAULT_LIMIT)))

    rejected = 0
    for query in NEGATIVE:
        results = module.search(entries, query)
        if not results:
            rejected += 1
        else:
            misses.append((query, "false hit: " + results[0][0]["path"]))

    total_positive = len(POSITIVE)
    total_negative = len(NEGATIVE)
    return {
        "positive": total_positive,
        "negative": total_negative,
        "top1": top1 / total_positive,
        "top3": top3 / total_positive,
        "reject": rejected / total_negative,
        "empty": empty,
        "chars_avg": sum(chars) / len(chars) if chars else 0.0,
        "chars_max": max(chars) if chars else 0,
        "misses": misses,
    }


def main():
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")

    parser = argparse.ArgumentParser(description="Offline retrieval benchmark for find-skill.py.")
    parser.add_argument("root", nargs="?", default=".")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--verbose", action="store_true", help="list every miss")
    args = parser.parse_args()

    report = evaluate(Path(args.root).resolve())
    passed = (
        report["top1"] >= TOP1_TARGET
        and report["top3"] >= TOP3_TARGET
        and report["reject"] >= REJECT_TARGET
        and report["chars_max"] <= CHARS_BUDGET
    )
    if args.json:
        print(json.dumps({**report, "thresholds": {
            "top1": TOP1_TARGET, "top3": TOP3_TARGET,
            "reject": REJECT_TARGET, "chars": CHARS_BUDGET,
        }, "passed": passed}, ensure_ascii=False, indent=1))
        return 0 if passed else 1

    positives = report["positive"]
    negatives = report["negative"]
    print("retrieval benchmark (offline, deterministic)")
    print("  cases: " + str(positives) + " positive, " + str(negatives) + " out-of-scope")
    print("  top-1: " + str(round(report["top1"] * 100, 1)) + "% (" + str(round(report["top1"] * positives)) + "/" + str(positives) + ", target >= " + str(int(TOP1_TARGET * 100)) + "%)")
    print("  top-3: " + str(round(report["top3"] * 100, 1)) + "% (target >= " + str(int(TOP3_TARGET * 100)) + "%)")
    print("  rejection: " + str(round(report["reject"] * 100, 1)) + "% (target >= " + str(int(REJECT_TARGET * 100)) + "%)")
    print("  injected chars: avg " + str(round(report["chars_avg"])) + ", max " + str(report["chars_max"]) + " (budget " + str(CHARS_BUDGET) + ")")
    if report["empty"]:
        print("  positive queries with no hit: " + str(report["empty"]))
    shown = report["misses"] if args.verbose else report["misses"][:12]
    if shown:
        print("  misses:")
        for query, reason in shown:
            print("  - " + query + " -> " + reason)
    print("result: " + ("PASS" if passed else "FAIL"))
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
