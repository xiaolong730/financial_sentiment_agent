# 金融舆情分析智能体

基于 Agent+LLM API 的工程化落地项目，实现金融舆情的自动化分析和结构化报告生成。

## 项目简介

金融舆情分析智能体是一个专注于金融领域舆情分析的人工智能系统。它能够：
- 自主规划任务执行流程
- 调用多种工具提取关键信息
- 生成结构化的分析报告
- 实时展示智能体的思考链路

### 核心特性

- **Agentic Workflow**：完整的问题解决流程，从需求解析到报告生成
- **多工具集成**：网页抓取、关键词提取、情感分析等工具无缝协作
- **高并发处理**：基于 Asyncio 的异步处理，支持任务池和限流控制
- **可视化界面**：双面板设计，左侧展示思考链路，右侧展示分析报告
- **Chain-of-Thought**：清晰展示智能体的推理过程，提高透明度

## 环境依赖

### Python 版本

- Python 3.8+

### 核心依赖

```
fastapi>=0.104.0
uvicorn>=0.24.0
aiohttp>=3.9.0
beautifulsoup4>=4.12.0
langchain>=0.1.0
python-dotenv>=1.0.0
requests>=2.31.0
```

详细依赖请参考 [backend/requirements.txt](backend/requirements.txt)

## 快速开始

### 1. 克隆项目

```bash
git clone <repository_url>
cd financial_sentiment_agent
```

### 2. 安装依赖

```bash
cd backend
pip install -r requirements.txt
```

### 3. 配置环境变量

复制环境变量模板并配置 API 密钥：

```bash
cp .env.example .env
```

然后编辑 `.env` 文件，设置您的 API 密钥：

```
# API Keys
DEEPSEEK_API_KEY=your_deepseek_api_key_here
KIMI_API_KEY=your_kimi_api_key_here

# LLM Configuration
DEFAULT_LLM=deepseek
TEMPERATURE=0.3
MAX_TOKENS=8000

# Application Configuration
CONCURRENT_LIMIT=10
RETRY_ATTEMPTS=3
```

### 4. 启动服务

```bash
cd backend
python app.py
```

服务启动后，访问 http://localhost:8000 确认服务运行正常。

### 5. 使用前端界面

在浏览器中打开 `frontend/index.html` 文件即可开始使用。

## 项目结构

```
financial_sentiment_agent/
├── backend/                    # 后端代码
│   ├── agent.py               # 智能体核心逻辑
│   ├── app.py                 # FastAPI 服务入口
│   ├── llm_api.py            # LLM API 调用封装
│   ├── tools.py               # 工具定义（网页抓取、情感分析）
│   └── requirements.txt        # Python 依赖列表
├── frontend/                   # 前端界面
│   └── index.html             # Web 交互界面
├── tests/                      # 测试用例
│   ├── test_agent.py          # 智能体功能测试
│   └── test_api.py            # API 接口测试
├── docs/                       # 项目文档
│   └── README.md              # 开发文档
├── .env.example               # 环境变量模板
└── .gitignore                 # Git 忽略配置
```

## 功能模块

### 1. 智能体核心 (agent.py)

负责整体流程控制：
- 解析用户需求
- 规划执行步骤
- 协调工具调用
- 生成结构化报告

### 2. 工具集 (tools.py)

#### 网页抓取工具
- 支持主流金融网站（东方财富网、同花顺财经、证券时报网）
- 异步并发抓取
- 智能正文提取

#### 情感分析工具
- 关键词提取（TOP10）
- 情感倾向分析（正面/负面/中性）
- 关键事件抽取

### 3. LLM API 封装 (llm_api.py)

统一接口支持多种大模型：
- DeepSeek-V3
- Kimi API

特性：
- 自适应限流处理
- 指数退避重试策略
- 文本分片与语义拼接

### 4. 前端界面 (index.html)

双面板设计：
- **左侧**：智能体思考链路实时展示
- **右侧**：结构化报告渲染

## API 接口

### 分析接口

**端点**: `POST /analyze`

**请求体**:
```json
{
  "user_input": "帮我分析 2026 年 Q1 新能源行业金融舆情趋势"
}
```

**响应**:
```json
{
  "report": "# 金融舆情分析报告\n\n## 舆情概述...",
  "logs": [
    {
      "timestamp": 1713849600,
      "stage": "需求解析",
      "message": "用户输入: 帮我分析 2026 年 Q1 新能源行业金融舆情趋势"
    }
  ]
}
```

## 开发指南

### 添加新工具

1. 在 `tools.py` 中定义工具函数

```python
@staticmethod
async def new_tool(param: str) -> Dict[str, Any]:
    """新工具描述"""
    # 工具实现
    return {"result": "tool result"}
```

2. 在 `agent.py` 的 `process_request` 方法中集成

### 接入新模型

1. 在 `llm_api.py` 中添加模型调用方法

```python
async def generate_new_model(self, prompt: str) -> Dict[str, Any]:
    """新模型调用"""
    # API 调用实现
    pass
```

2. 在 `.env` 中配置新的 API 密钥

## 测试

运行所有测试：

```bash
cd tests
python test_api.py
```

## 注意事项

1. **API 密钥安全**：请勿将 API 密钥提交到代码仓库，使用环境变量管理
2. **并发控制**：建议并发数不超过 10，避免触发 API 限流
3. **错误处理**：系统会自动重试失败的工具调用（最多 3 次）
4. **文本限制**：单条分析文本不超过 5000 字

## License

MIT License

## 联系方式

如有问题，请提交 Issue 或联系项目维护者。
