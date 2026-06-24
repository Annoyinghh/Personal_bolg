# LangChain 学习之路

> 从零开始，系统学习 LangChain —— 构建 LLM 应用的核心框架

## 目录结构

```
langchain-learning/
├── src/                        # 核心学习代码
│   ├── 01_first_chat.py        # 第一课：模型对话流 (PromptTemplate → LLM → Parser)
│   └── 02_multi_turn_chat.py  # 第二课：多轮对话记忆
├── examples/                   # 扩展示例
├── notebooks/                  # Jupyter Notebook 交互学习
├── requirements.txt            # pip 依赖
├── environment.yml             # conda 环境配置
├── .env.example                # 环境变量模板
└── .env                        # 你的真实 API Key（不提交 git！）
```

---

## 快速开始

### 第一步：创建 conda 虚拟环境

```bash
# 方式 A：从 environment.yml 一键创建（推荐）
conda env create -f environment.yml
conda activate langchain-env

# 方式 B：手动创建后用 pip 安装
conda create -n langchain-env python=3.11 -y
conda activate langchain-env
pip install -r requirements.txt
```

### 第二步：配置 API Key

```bash
# 复制模板
cp .env.example .env
# 编辑 .env，填入你的 API Key
```

> **国内推荐使用 DeepSeek**：注册地址 https://platform.deepseek.com
> 价格极低，兼容 OpenAI SDK，开箱即用。

### 第三步：运行第一个对话流

```bash
conda activate langchain-env
python src/01_first_chat.py
```

---

## 学习路线图

| 章节 | 文件 | 核心概念 |
|------|------|----------|
| 第一课 | `01_first_chat.py` | PromptTemplate、ChatModel、OutputParser、LCEL 管道 |
| 第二课 | `02_multi_turn_chat.py` | 对话历史、MessagesPlaceholder、多轮记忆 |
| 第三课（待完成） | `03_rag_basic.py` | RAG 检索增强生成、向量数据库 |
| 第四课（待完成） | `04_agent_tools.py` | Agent、Tools、ReAct 推理 |

---

## 核心概念速查

### LCEL 管道语法
```python
chain = prompt | llm | parser
result = chain.invoke({"key": "value"})
```

### 三大组件
- **PromptTemplate**：结构化提示词模板，支持变量插值
- **ChatModel**：对话模型（ChatOpenAI、ChatOllama 等）
- **OutputParser**：解析模型输出（字符串、JSON、列表等）

---

## 常用 API Key 获取

| 服务 | 地址 | 特点 |
|------|------|------|
| DeepSeek | https://platform.deepseek.com | 国内可用，价格极低 |
| OpenAI | https://platform.openai.com | 功能最全，需要代理 |
| 智谱 AI | https://open.bigmodel.cn | 国内可用，有免费额度 |
| Ollama（本地） | https://ollama.com | 完全免费，本地运行 |
