# llamaindex — API 参考

> 本文是 [../SKILL.md](../SKILL.md) 的补充参考：收录完整的类型、参数、命令与示例。先读 SKILL.md 的高频用法，需要细节时再按小节查本文。

## Contents

- 核心 API/命令

---

## 核心 API/命令

### 全局设置（Settings）

`Settings` 是全局单例，统一配置 LLM、嵌入模型与切分器，未显式传入的组件会回退到这里的默认值：

```python
from llama_index.core import Settings
from llama_index.llms.openai import OpenAI
from llama_index.embeddings.openai import OpenAIEmbedding
from llama_index.core.node_parser import SentenceSplitter

Settings.llm = OpenAI(model="gpt-4o-mini", temperature=0)
Settings.embed_model = OpenAIEmbedding(model="text-embedding-3-small")
Settings.text_splitter = SentenceSplitter(chunk_size=1024, chunk_overlap=200)
```

本地模型替换（离线场景）：

```python
from llama_index.embeddings.huggingface import HuggingFaceEmbedding
from llama_index.llms.ollama import Ollama
from llama_index.core import Settings

Settings.embed_model = HuggingFaceEmbedding(model_name="BAAI/bge-small-zh-v1.5")
Settings.llm = Ollama(model="qwen3:8b", request_timeout=120.0)
```

### 文档加载与切分

```python
from llama_index.core import SimpleDirectoryReader, Document
from llama_index.core.node_parser import SentenceSplitter

# 加载整个目录（可用 input_files 指定文件）
documents = SimpleDirectoryReader("data").load_data()
documents = SimpleDirectoryReader(input_files=["gis_manual.pdf"]).load_data()

# 也可直接构造 Document
documents = [Document(text="...", metadata={"source": "spec.md"})]

# 切分为节点
parser = SentenceSplitter(chunk_size=1024, chunk_overlap=200)
nodes = parser.get_nodes_from_documents(documents)
```

要点：`chunk_overlap` 必须小于 `chunk_size`；中文文档建议减小 `chunk_size` 并按标点切分；保留 `metadata` 便于溯源。

### 索引构建与持久化

```python
from llama_index.core import VectorStoreIndex, StorageContext, load_index_from_storage

index = VectorStoreIndex.from_documents(documents)
index.storage_context.persist("storage")          # 持久化到磁盘

# 下次直接加载，无需重新向量化
storage_context = StorageContext.from_defaults(persist_dir="storage")
index = load_index_from_storage(storage_context)
```

也可在构建时指定切分器：`VectorStoreIndex.from_documents(documents, transformations=[SentenceSplitter(...)])`。

### 向量库对接

内存向量库适合快速试验；生产环境把外部向量库挂到 `StorageContext` 即可，索引代码基本不变：

```python
import chromadb
from llama_index.core import VectorStoreIndex, StorageContext
from llama_index.vector_stores.chroma import ChromaVectorStore

client = chromadb.PersistentClient(path="./chroma_db")
collection = client.get_or_create_collection("gis_docs")
vector_store = ChromaVectorStore(chroma_collection=collection)

storage_context = StorageContext.from_defaults(vector_store=vector_store)
index = VectorStoreIndex.from_documents(documents, storage_context=storage_context)
```

```python
from sqlalchemy import make_url
from llama_index.core import VectorStoreIndex, StorageContext
from llama_index.vector_stores.postgres import PGVectorStore

url = make_url("postgresql://user:pass@localhost:5432")
vector_store = PGVectorStore.from_params(
    database="vector_db",
    host=url.host,
    port=url.port,
    user=url.username,
    password=url.password,
    table_name="gis_docs",
    embed_dim=1536,                                # 需与嵌入模型维度一致
    hybrid_search=True,                            # 向量 + 全文混合检索
    text_search_config="simple",
)
storage_context = StorageContext.from_defaults(vector_store=vector_store)
index = VectorStoreIndex.from_documents(documents, storage_context=storage_context)
```

从已有向量库恢复索引：`VectorStoreIndex.from_vector_store(vector_store=vector_store)`。

`embed_dim` 必须与所选嵌入模型的输出维度一致（如 `text-embedding-3-small` 为 1536），否则写入报错。

### 查询引擎与响应模式

```python
query_engine = index.as_query_engine()             # 默认 response_mode="compact"
response = query_engine.query("如何做栅格重投影？")
print(response)                                    # 答案文本
for node in response.source_nodes:
    print(node.metadata.get("source"), node.score)  # 溯源
```

常用响应模式：

| response_mode | 说明 |
|------|------|
| `compact` | 默认。拼接尽可能多的节点后合成，LLM 调用较少 |
| `refine` | 逐节点迭代改进答案，更细致但调用多 |
| `tree_summarize` | 递归归并各节点答案，适合摘要类问题 |
| `simple_summarize` | 截断所有节点塞进单次 prompt，快但可能丢细节 |
| `no_text` | 只检索不生成，用于查看 `source_nodes` |

```python
# 流式输出
index.as_query_engine(streaming=True).query("总结这份规范").print_response_stream()
# 摘要场景
index.as_query_engine(response_mode="tree_summarize")
```

### 聊天引擎（多轮）

```python
from llama_index.core.memory import ChatMemoryBuffer

memory = ChatMemoryBuffer.from_defaults(token_limit=3000)
chat_engine = index.as_chat_engine(
    chat_mode="condense_plus_context",             # 见下表
    memory=memory,
    verbose=True,
)
print(chat_engine.chat("这份数据用什么坐标系？"))
print(chat_engine.chat("那它的精度是多少？"))       # 保留上文
chat_engine.reset()                                # 清空历史
```

`chat_mode` 取值：`best`（自动选择）、`condense_question`、`context`、`condense_plus_context`（推荐默认）、`simple`（纯 LLM 对话）、`react`（ReAct Agent）、`openai`（OpenAI Agent）。

### 路由（RouterQueryEngine）

当存在多个数据源或多种检索方式时，用 LLM 选择器按工具描述路由：

```python
from llama_index.core.query_engine import RouterQueryEngine
from llama_index.core.selectors import LLMSingleSelector, PydanticSingleSelector
from llama_index.core.tools import QueryEngineTool

spec_tool = QueryEngineTool.from_defaults(
    query_engine=spec_engine,
    description="查询测绘规范条款与术语定义，适合规范类问题",
)
catalog_tool = QueryEngineTool.from_defaults(
    query_engine=catalog_engine,
    description="查询空间数据目录与图层元数据，适合数据检索类问题",
)

router = RouterQueryEngine(
    selector=PydanticSingleSelector.from_defaults(),
    query_engine_tools=[spec_tool, catalog_tool],
)
print(router.query("2000 国家大地坐标系的定义是什么？"))
```

`LLMSingleSelector` 把选项以文本注入提示词；`PydanticSingleSelector` 走函数调用返回结构化结果。多选场景用 `LLMMultiSelector` / `PydanticMultiSelector`。

### 工作流（Workflows）

Workflows 是事件驱动、按步骤执行的编排模型：每个 `@step` 接收一个事件、返回一个事件，返回事件的类型决定下一个执行的步骤。

```python
from llama_index.core.workflow import Workflow, step, Event, StartEvent, StopEvent

class ParsedEvent(Event):
    nodes_count: int

class IngestFlow(Workflow):
    @step
    async def parse(self, ev: StartEvent) -> ParsedEvent:
        docs = SimpleDirectoryReader(ev.data_dir).load_data()
        index = VectorStoreIndex.from_documents(docs)
        return ParsedEvent(nodes_count=len(docs))

    @step
    async def report(self, ev: ParsedEvent) -> StopEvent:
        return StopEvent(result=f"已索引 {ev.nodes_count} 个文档")

w = IngestFlow(timeout=120, verbose=True)
result = await w.run(data_dir="data")               # 关键字参数进入 StartEvent
print(result)
```

要点：`StartEvent` / `StopEvent` 由框架提供；自定义事件是 Pydantic 对象；`Context`（`ctx.store`、`ctx.send_event`）用于跨步骤共享状态与动态分发。

### Agent 与工具

```python
from llama_index.core.agent.workflow import FunctionAgent
from llama_index.core.tools import FunctionTool

def multiply(a: float, b: float) -> float:
    """Multiply two numbers and return the product."""
    return a * b

agent = FunctionAgent(
    tools=[multiply, FunctionTool.from_defaults(fn=multiply)],
    llm=Settings.llm,
    system_prompt="你是助手，需要计算时调用工具。",
)
response = await agent.run(user_msg="20 + 2 * 4 等于多少？")
```

`FunctionAgent` 依据工具名、参数、docstring 与类型注解选择工具；普通函数可直接传入，`FunctionTool.from_defaults` 可显式指定名称与描述。其余 Agent 实现包括 `ReActAgent`、`CodeActAgent`。

---

