# 预测市场小白助手 | Prediction Market Novice Assistant

AI 驱动的期望值（EV）分析助手，帮助普通用户在 Polymarket/Kalshi 预测市场上做出理性决策。

## 功能特性

- 🤖 **AI 概率估算** - 利用 AI（浏览器模式复用你已有的 ChatGPT/Claude 订阅）基于最新新闻分析真实概率
- 📊 **期望值 EV 计算** - 使用公式 `EV = P_real × Max_Profit - (1-P_real) × Max_Loss` 计算期望收益
- 🌐 **双模式支持** - API 直连模式 / Playwright 浏览器自动化模式
- 📰 **新闻聚合** - 自动拉取最近 72 小时相关新闻提供给 AI 参考
- 🔄 **Mock 模式** - 内置 2026 年真实场景 mock 数据，零 API key 即可体验
- 🐳 **容器化** - Docker + Docker Compose 一键启动
- 📱 **响应式前端** - React + Tailwind CSS，移动端友好

## EV 计算原理

对于 1 美元面值的二元预测市场合约，EV 计算简化为：

```
EV = P_real - Current_Ask_Price - fees
```

- `P_real` = AI 估算的真实概率
- `Current_Ask_Price` = 市场当前卖出价格（也就是你买入的价格），也就是市场隐含概率
- 如果 `EV > 0` → 长期来看期望收益为正，推荐买入
- 如果 `EV < 0` → 期望收益为负，不推荐买入

## 快速开始

### 1. 克隆项目

```bash
git clone <repo-url>
cd prediction-market-assistant
```

### 2. 配置环境变量

```bash
cp .env.example .env
# 编辑 .env 文件填入你的 API keys（MOCK_MODE=true 不需要）
```

默认配置：
- `MOCK_MODE=true` - 使用 mock 数据体验，不需要任何 API keys
- `AI_MODE=browser` - 浏览器模式，复用你的 ChatGPT/Claude 网页订阅
- `AI_BROWSER=chatgpt` - 选择使用 ChatGPT 还是 Claude

### 3. Docker Compose 启动

```bash
docker-compose up --build
```

启动后访问：
- 前端: http://localhost:5173
- 后端 API 文档: http://localhost:8000/docs

### 本地开发（不用 Docker）

**后端：**
```bash
cd backend
# 使用 uv 安装依赖
uv pip install -r pyproject.toml
# 如果使用浏览器模式需要安装 Playwright
playwright install chromium
# 启动
uvicorn app.main:app --reload --port 8000
```

**前端：**
```bash
cd frontend
npm install
npm run dev
```

## 配置说明

| 变量 | 说明 | 默认 |
|------|------|------|
| `MOCK_MODE` | 启用 mock 数据，不需要 API keys | `true` |
| `AI_MODE` | `api` 直接 API 调用 / `browser` 浏览器自动化 | `browser` |
| `AI_BROWSER` | 使用哪个 AI: `chatgpt` / `claude` | `chatgpt` |
| `POLYMARKET_API_KEY` | Polymarket API Key (可选) | - |
| `KALSHI_API_KEY` | Kalshi API Key (可选) | - |
| `GNEWS_API_KEY` | GNews API Key（获取新闻） | - |
| `DEFAULT_FEE_PERCENT` | 平台手续费百分比 | `2.0` |
| `NEWS_WINDOW_HOURS` | 搜索多少小时内的新闻 | `72` |
| `MAX_NEWS_ARTICLES` | 最多返回多少篇新闻 | `10` |
| `PLAYWRIGHT_HEADLESS` | 无头模式运行浏览器 | `true` |
| `PLAYWRIGHT_USER_DATA_DIR` | Chrome 用户数据目录（保持登录） | `./chrome-profile` |

## 浏览器模式说明

浏览器模式通过 Playwright 自动化你已有的 Chrome 配置文件，可以复用你已经登录的 ChatGPT/Claude 订阅，不需要额外购买 API key。

**首次使用设置：**
1. 在你的 Docker 主机创建 `./chrome-profile` 目录
2. 第一次启动时，Playwright 会使用这个目录保存浏览器状态
3. 你需要在浏览器中完成一次登录（ChatGPT 或 Claude）
4. 之后每次启动都会保持登录状态

**在 Docker 中安装浏览器：**
在 `docker-compose.yml` 中设置 `INSTALL_BROWSERS=true`：
```bash
export INSTALL_BROWSERS=true
docker-compose up --build
```

## 项目结构

```
prediction-market-assistant/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   └── routes.py         # API 路由
│   │   ├── core/
│   │   │   ├── config.py         # Pydantic Settings 配置
│   │   │   └── ev_calculator.py  # EV 计算核心
│   │   ├── models/
│   │   │   └── schemas.py        # Pydantic 数据模型
│   │   └── services/
│   │       ├── __init__.py       # 服务工厂（MOCK_MODE 切换）
│   │       ├── ai_analyst.py     # AI 分析协调服务
│   │       ├── browser_automation.py  # Playwright 自动化
│   │       ├── kalshi.py         # Kalshi API 客户端
│   │       ├── mock_data.py      # Mock 数据
│   │       ├── news.py           # GNews API
│   │       └── polymarket.py     # Polymarket API
│   ├── Dockerfile
│   └── pyproject.toml
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   └── AnalysisReport.jsx  # 分析报告组件
│   │   ├── App.jsx               # 主应用
│   │   ├── main.jsx              # 入口
│   │   └── index.css             # 样式（Tailwind）
│   ├── public/
│   ├── Dockerfile
│   ├── package.json
│   ├── tailwind.config.js
│   └── vite.config.js
├── .env.example
├── .gitignore
├── docker-compose.yml
└── README.md
```

## 技术栈

- **后端**: Python 3.11 + FastAPI + Pydantic Settings + httpx + Playwright
- **前端**: React 18 + Vite + Tailwind CSS + Recharts
- **容器化**: Docker + Docker Compose
- **数据来源**: Polymarket CLOB API, Kalshi API, GNews API

## 许可证

MIT
