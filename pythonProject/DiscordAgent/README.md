# Discord 对话分析 Agent (Discord Log Analyzer)

基于 LangChain ReAct 架构的智能对话分析工具，专为处理 Discord 导出的 Excel 日志设计。

## 核心功能
- **自动化分析**：Agent 自动执行“加载 -> 切分会话 -> 业务评估 -> 报表汇总”的全流程。
- **本地模型支持**：支持通过 Ollama 或 LM Studio 接入本地大模型（如 Qwen2.5），保护数据隐私。
- **业务有效性识别**：自动判定对话是否为有效业务咨询，过滤推销和无意义内容。
- **关键指标计算**：自动提取订单号，计算客服首次响应时间，统计有效/无效比率。
- **文件进出**：直接读取 Excel 文件并产出分析报表。

## 快速开始

### 1. 环境准备
确保已安装以下依赖：
```bash
pip install pandas openpyxl langchain-openai
```

### 2. 配置本地模型
编辑 `config/rag.yml`，设置你的本地模型信息：
```yaml
use_local_model: true
local_base_url: http://localhost:11434/v1
local_model_name: qwen2.5:7b
```

### 3. 运行分析
将 Discord 导出的 Excel 放入目录，运行：
```bash
python main_analyzer.py path/to/your/input.xlsx --output report.xlsx
```

## Django 集成
参考 `django_integration_example.txt` 了解如何将分析能力集成到 Django 的 View 中，实现文件上传后的自动分析。

## 目录结构
- `agent/`: Agent 核心逻辑。
- `agent/tools/`: 专门用于 Excel 和指标计算的工具集。
- `config/`: 配置文件。
- `model/`: 模型工厂类。
- `utils/`: Excel 读写与工具函数。
- `main_analyzer.py`: 命令行入口脚本。
