# AI 监测自主工作流平台

基于 FastAPI 和 LangGraph 构建的智能监测系统，实现自动化的业务数据监测、分析和报告生成。

## 🌟 功能特性

### 1. 智能监测工作流
- 基于 LangGraph 构建多节点工作流
- 自动完成数据采集、分析、预测和报告生成
- 支持异步执行，提高处理效率

### 2. KPI 数据管理
- 实时监测订单量、销售额、转化率等关键指标
- 支持自定义 KPI 数据结构
- 提供 KPI 数据查询和可视化接口

### 3. 库存告警系统
- 自动检测低库存商品
- 支持自定义安全阈值
- 提供告警查询和处理功能

### 4. AI 数据分析
- 集成智谱 AI 大语言模型
- 智能分析业务数据，生成洞察报告
- 支持自然语言查询和分析

### 5. 趋势预测
- 基于历史数据预测业务趋势
- 生成可视化预测报告
- 支持自定义预测周期

### 6. 灵活的任务调度
- 支持自定义监测频率
- 任务状态管理和监控
- 支持动态调整监测任务

## 🛠️ 技术栈

| 类别 | 技术/框架 | 版本 |
|------|-----------|------|
| 后端框架 | FastAPI | 最新 |
| 数据库 ORM | SQLAlchemy | 最新 |
| AI 工作流 | LangGraph | 最新 |
| 大语言模型 | 智谱 AI (ChatZhipuAI) | 最新 |
| 任务调度 | APScheduler | 最新 |
| 数据验证 | Pydantic | 最新 |
| 数据库 | MySQL | 8.0+ |
| 开发语言 | Python | 3.9+ |

## 📁 项目结构

```
backend/
├── src/                    # 源代码目录
│   ├── main.py             # 项目入口点
│   ├── api/                # API 路由层
│   │   ├── __init__.py     # 路由注册
│   │   └── routes/         # 具体路由实现
│   │       └── combined.py  # 合并后的所有路由
│   ├── brain/              # AI 智能层
│   │   ├── monitoring_agent.py # AI 监测智能体
│   │   └── prediction_analyzer.py # 预测分析器
│   ├── core/               # 核心功能层
│   │   ├── business_tools.py # 业务逻辑（KPI+告警）
│   │   ├── scheduler.py     # 任务调度器
│   │   └── settings.py      # 系统配置
│   └── models/             # 数据模型层
│       ├── combined.py      # 合并后的所有模型
│       ├── database.py      # 数据库配置
│       └── schemas.py       # 数据验证模型
├── requirements.txt         # 项目依赖
└── .gitignore              # Git 忽略文件
```

## 🚀 快速开始

### 1. 环境准备

#### 1.1 安装 Python

确保安装了 Python 3.9 或更高版本：

```bash
python --version
```

#### 1.2 安装依赖

```bash
# 进入项目目录
cd backend

# 安装依赖
pip install -r requirements.txt
```

#### 1.3 配置环境变量

创建 `.env` 文件，配置必要的环境变量：

```env
# API 设置
API_V1_STR=/api/v1
PROJECT_NAME="AI 监测自主工作流平台"
DEBUG=True

# 数据库配置
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=password
DB_NAME=ai_monitor

# Redis 配置（可选）
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_PASSWORD=
REDIS_DB=0

# 智谱 AI 配置
ZHIPU_API_KEY=your_zhipu_api_key
ZHIPU_MODEL=glm-4

# 调度器设置
SCHEDULER_INTERVAL="0 9 * * *"  # 每天早上 9 点执行
```

### 2. 数据库初始化

确保 MySQL 服务已启动，然后运行以下命令创建数据库表：

```bash
python -c "from src.models.database import engine, Base; Base.metadata.create_all(bind=engine)"
```

### 3. 启动项目

#### 3.1 开发模式

```bash
uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
```

#### 3.2 生产模式

```bash
# 使用 Gunicorn（推荐）
gunicorn -w 4 -k uvicorn.workers.UvicornWorker src.main:app --bind 0.0.0.0:8000
```

### 4. 访问应用

- **应用地址**：http://localhost:8000
- **API 文档**：http://localhost:8000/docs（Swagger UI）
- **API 文档**：http://localhost:8000/redoc（ReDoc）

## 📚 API 文档

项目提供了完整的 API 文档，可通过以下方式访问：

- **Swagger UI**：http://localhost:8000/docs
- **ReDoc**：http://localhost:8000/redoc

主要 API 端点：

### 监测相关
- `GET /api/v1/monitoring/kpi-data` - 获取 KPI 数据
- `POST /api/v1/monitoring/kpi-data` - 创建 KPI 数据
- `GET /api/v1/monitoring/inventory-alerts` - 获取库存告警
- `POST /api/v1/monitoring/run-monitoring` - 运行监测工作流

### 告警相关
- `GET /api/v1/alerts` - 获取告警列表
- `GET /api/v1/alerts/{alert_id}` - 获取单个告警
- `PUT /api/v1/alerts/{alert_id}` - 更新告警
- `POST /api/v1/alerts/{alert_id}/resolve` - 解决告警

### 任务管理
- `POST /api/v1/monitoring/start-monitoring-task` - 启动监测任务
- `POST /api/v1/monitoring/stop-monitoring-task` - 停止监测任务
- `GET /api/v1/monitoring/monitoring-task-status` - 获取任务状态

## 📝 开发指南

### 1. 代码规范

- 遵循 PEP 8 代码风格
- 使用类型提示
- 编写清晰的注释
- 每个函数和方法都应有文档字符串

### 2. 测试

```bash
# 运行测试
pytest

# 运行测试并生成覆盖率报告
pytest --cov=src
```

### 3. 代码检查

```bash
# 使用 flake8 检查代码风格
flake8 src

# 使用 black 格式化代码
black src

# 使用 isort 排序导入
isort src
```

## 🤝 贡献指南

欢迎对项目进行贡献！请按照以下步骤：

1. Fork 项目
2. 创建功能分支：`git checkout -b feature/AmazingFeature`
3. 提交更改：`git commit -m 'Add some AmazingFeature'`
4. 推送到分支：`git push origin feature/AmazingFeature`
5. 打开 Pull Request

## 📄 许可证

本项目采用 MIT 许可证 - 查看 [LICENSE](LICENSE) 文件了解详情。

## 📞 联系方式

- 项目链接：https://gitee.com/hem-haw-haw-haw/ai-monitoring-backend.git
- 问题反馈：https://gitee.com/hem-haw-haw-haw/ai-monitoring-backend/issues

## 📋 待办事项

- [ ] 实现更多 AI 分析功能
- [ ] 添加数据可视化仪表盘
- [ ] 支持多数据源集成
- [ ] 实现更复杂的工作流分支逻辑
- [ ] 添加单元测试和集成测试

---

**AI 监测自主工作流平台** - 让业务监测更智能、更高效！ 🚀
