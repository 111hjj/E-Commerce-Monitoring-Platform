# AI监控后端系统 (AI Monitoring Backend)

基于FastAPI构建的智能监控后端系统，提供KPI数据监控、库存预警、预测分析和告警管理功能。

## 项目概述

AI监控后端是一个企业级监控解决方案，集成了实时数据采集、智能预测分析和自动化告警管理。系统采用异步架构设计，支持高并发请求，并提供灵活的任务调度机制。

### 核心功能

- **KPI数据监控**: 实时获取和监控关键绩效指标数据
- **库存预警**: 自动检测库存异常并生成预警
- **智能预测分析**: 基于历史数据预测销售趋势和库存需求
- **告警管理**: 完整的告警生命周期管理（创建、更新、解决）
- **任务调度**: 可配置的监控任务调度系统
- **报告生成**: 自动生成监控报告和预测报告

## 项目结构

```
ai-monitoring-backend/
├── src/
│   ├── api/                    # API路由层
│   │   └── routes/
│   │       └── combined.py     # 综合路由定义
│   ├── brain/                  # 核心业务逻辑
│   │   ├── monitoring_agent.py # 监控代理
│   │   └── prediction_analyzer.py # 预测分析器
│   ├── core/                   # 核心工具和配置
│   │   ├── business_tools.py   # 业务工具
│   │   ├── scheduler.py        # 任务调度器
│   │   └── settings.py         # 配置管理
│   ├── models/                 # 数据模型
│   │   ├── combined.py         # 综合数据模型
│   │   ├── database.py         # 数据库连接
│   │   └── schemas.py          # Pydantic模式
│   ├── main.py                 # 应用入口
│   └── api/__init__.py
├── requirements.txt            # 依赖包
├── LICENSE                     # 许可证
└── .gitignore                  # Git忽略配置
```

## 技术栈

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

## 安装部署

### 环境要求

- Python 3.9+
- MySQL 8.0+

### 安装步骤

1. **克隆项目**
```bash
git clone https://gitee.com/hem-haw-haw-haw/ai-monitoring-backend.git
cd ai-monitoring-backend
```

2. **创建虚拟环境**
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# 或
.\venv\Scripts\activate   # Windows
```

3. **安装依赖**
```bash
pip install -r requirements.txt
```

4. **配置环境变量**
创建 `.env` 文件并配置数据库连接：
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

5. **启动服务**
```bash
uvicorn src.main:app --host 0.0.0.0 --port 8000 --reload
```

## API文档

启动服务后访问: `http://localhost:8000/docs`

### 核心API端点

#### 监控管理
| 方法 | 端点 | 描述 |
|------|------|------|
| GET | `/monitoring/kpi-data` | 获取KPI数据列表 |
| POST | `/monitoring/kpi-data` | 创建新的KPI数据 |
| GET | `/monitoring/inventory-alerts` | 获取库存预警列表 |
| PUT | `/monitoring/inventory-alerts/{alert_id}/resolve` | 解决库存预警 |
| GET | `/monitoring/reports` | 获取监控报告 |
| POST | `/monitoring/run-monitoring` | 执行监控任务 |
| POST | `/monitoring/start-monitoring-task` | 启动监控任务 |
| POST | `/monitoring/stop-monitoring-task` | 停止监控任务 |
| GET | `/monitoring/monitoring-task-status` | 获取任务状态 |
| GET | `/monitoring/monitoring-tasks` | 获取所有监控任务 |

#### 告警管理
| 方法 | 端点 | 描述 |
|------|------|------|
| GET | `/alerts` | 获取告警列表（支持状态、级别、类型过滤） |
| GET | `/alerts/{alert_id}` | 获取单个告警详情 |
| PUT | `/alerts/{alert_id}` | 更新告警信息 |
| POST | `/alerts/{alert_id}/resolve` | 解决告警 |
| GET | `/alerts/count/summary` | 获取告警统计摘要 |

#### 系统状态
| 方法 | 端点 | 描述 |
|------|------|------|
| GET | `/` | 根路径 |
| GET | `/health` | 健康检查 |

### 请求示例

**获取告警列表**:
```bash
curl -X GET "http://localhost:8000/alerts?status=active&level=high&limit=10"
```

**创建KPI数据**:
```bash
curl -X POST "http://localhost:8000/monitoring/kpi-data" \
  -H "Content-Type: application/json" \
  -d '{"metric_name": "sales", "value": 1500.0, "timestamp": "2024-01-01T10:00:00"}'
```

**启动监控任务**:
```bash
curl -X POST "http://localhost:8000/monitoring/start-monitoring-task" \
  -H "Content-Type: application/json" \
  -d '{"interval": 300, "task_id": "custom_monitoring"}'
```

## 核心模块说明

### 1. 监控代理 (Monitoring Agent)

负责执行监控逻辑，包括数据采集、库存检查和报告生成。

```python
# 主要功能
async def fetch_kpi_data(state: Dict[str, Any]) -> Dict[str, Any]:
    """采集KPI数据"""

async def check_inventory(state: Dict[str, Any]) -> Dict[str, Any]:
    """检查库存状态"""

async def analyze_data(state: Dict[str, Any]) -> Dict[str, Any]:
    """分析监控数据"""

async def predict_analysis(state: Dict[str, Any]) -> Dict[str, Any]:
    """执行预测分析"""

async def generate_report(state: Dict[str, Any]) -> Dict[str, Any]:
    """生成监控报告"""
```

### 2. 预测分析器 (Prediction Analyzer)

基于历史数据进行智能预测分析。

```python
class PredictionAnalyzer:
    def get_historical_kpi_data(self, days: int = 30) -> pd.DataFrame:
        """获取历史KPI数据"""
    
    def simple_linear_regression(self, x: np.array, y: np.array) -> tuple:
        """简单线性回归分析"""
    
    def predict_sales(self, days: int = 7) -> Dict[str, Any]:
        """销售预测"""
    
    def predict_inventory_demand(self, product_id: int = None, days: int = 7) -> Dict[str, Any]:
        """库存需求预测"""
    
    def generate_prediction_report(self) -> Dict[str, Any]:
        """生成预测报告"""
```

### 3. 告警管理器 (Alert Manager)

统一的告警管理接口。

```python
class AlertManager:
    def get_alerts(self, status=None, level=None, alert_type=None, limit=100, offset=0):
        """获取告警列表"""
    
    def get_alert(self, alert_id):
        """获取单个告警"""
    
    def create_alert(self, alert_data):
        """创建告警"""
    
    def update_alert(self, alert_id, status=None, resolved_by=None, resolution_note=None):
        """更新告警"""
    
    def delete_alert(self, alert_id):
        """删除告警"""
```

### 4. 任务调度器 (Monitoring Scheduler)

管理监控任务的启动、停止和状态查询。

```python
class MonitoringScheduler:
    def start_monitoring_task(self, interval: int = 300, task_id: str = "default_monitoring"):
        """启动监控任务"""
    
    def stop_monitoring_task(self, task_id: str = "default_monitoring"):
        """停止监控任务"""
    
    def get_task_status(self, task_id: str = "default_monitoring"):
        """获取任务状态"""
    
    def get_all_tasks(self):
        """获取所有任务"""
    
    def shutdown(self):
        """关闭调度器"""
```

## 告警类型与级别

### 告警状态 (AlertStatus)
- `active`: 活跃
- `resolved`: 已解决
- `pending`: 待处理

### 告警级别 (AlertLevel)
- `critical`: 严重
- `high`: 高
- `medium`: 中
- `low`: 低

### 告警类型 (AlertType)
- `inventory`: 库存预警
- `performance`: 性能预警
- `error`: 错误预警
- `security`: 安全预警

## 监控报告

系统支持自动生成两种类型的报告：

1. **监控报告**: 包含实时监控数据和分析结果
2. **预测报告**: 基于历史数据的预测分析报告

## 安全特性

- 输入数据验证
- 数据库连接安全
- 异步任务隔离
- 错误处理和日志记录

## 开发指南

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

## 贡献指南

1. Fork 本仓库
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 创建 Pull Request

## 许可证

本项目采用 MIT 许可证 - 详情请查看 [LICENSE](LICENSE) 文件。

## 联系方式

- 项目地址: https://gitee.com/hem-haw-haw-haw/ai-monitoring-backend
- 问题反馈: 请在项目Issue页面提交

---

**技术支持**: 基于 FastAPI + LangGraph + 智谱AI 构建，提供完整的API接口和自动生成的文档。