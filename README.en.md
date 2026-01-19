# AI Monitoring Backend

An intelligent monitoring backend system built on FastAPI, providing KPI data monitoring, inventory alerts, predictive analytics, and alert management.

## 🚀 Project Overview

AI Monitoring Backend is an enterprise-grade monitoring solution that integrates real-time data collection, intelligent predictive analytics, and automated alert management. The system adopts an asynchronous architecture design to support high-concurrency requests and provides a flexible task scheduling mechanism.

### Core Features

- **KPI Data Monitoring**: Real-time acquisition and monitoring of key performance indicator data
- **Inventory Alerts**: Automatic detection of inventory anomalies and generation of alerts
- **Intelligent Predictive Analytics**: Forecast sales trends and inventory demand based on historical data
- **Alert Management**: Complete alert lifecycle management (creation, update, resolution)
- **Task Scheduling**: Configurable monitoring task scheduler
- **Report Generation**: Automatic generation of monitoring and predictive reports

## 📁 Project Structure

```
ai-monitoring-backend/
├── src/
│   ├── api/                    # API routing layer
│   │   └── routes/
│   │       └── combined.py     # Combined route definitions
│   ├── brain/                  # Core business logic
│   │   ├── monitoring_agent.py # Monitoring agent
│   │   └── prediction_analyzer.py # Prediction analyzer
│   ├── core/                   # Core utilities and configuration
│   │   ├── business_tools.py   # Business utilities
│   │   ├── scheduler.py        # Task scheduler
│   │   └── settings.py         # Configuration management
│   ├── models/                 # Data models
│   │   ├── combined.py         # Combined data models
│   │   ├── database.py         # Database connection
│   │   └── schemas.py          # Pydantic schemas
│   ├── main.py                 # Application entry point
│   └── api/__init__.py
├── requirements.txt            # Dependencies
├── LICENSE                     # License
└── .gitignore                  # Git ignore configuration
```

## 🛠 Technology Stack

- **Framework**: FastAPI + Uvicorn
- **Database**: SQLAlchemy (supports multiple databases)
- **Task Scheduling**: APScheduler
- **Data Processing**: Pandas + NumPy
- **API Documentation**: OpenAPI 3.0 (auto-generated Swagger UI)

## 📦 Installation & Deployment

### Requirements

- Python 3.8+
- PostgreSQL/MySQL/SQLite

### Installation Steps

1. **Clone the project**
```bash
git clone https://gitee.com/hem-haw-haw-haw/ai-monitoring-backend.git
cd ai-monitoring-backend
```

2. **Create virtual environment**
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# or
.\venv\Scripts\activate   # Windows
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Configure environment variables**
Create a `.env` file and configure the database connection:
```env
DATABASE_URL=postgresql://user:password@localhost/monitoring_db
API_HOST=0.0.0.0
API_PORT=8000
```

5. **Start the service**
```bash
uvicorn src.main:app --host 0.0.0.0 --port 8000 --reload
```

## 📡 API Documentation

Access after starting the service: `http://localhost:8000/docs`

### Core API Endpoints

#### Monitoring Management
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/monitoring/kpi-data` | Get list of KPI data |
| POST | `/monitoring/kpi-data` | Create new KPI data |
| GET | `/monitoring/inventory-alerts` | Get inventory alert list |
| PUT | `/monitoring/inventory-alerts/{alert_id}/resolve` | Resolve inventory alert |
| GET | `/monitoring/reports` | Get monitoring reports |
| POST | `/monitoring/run-monitoring` | Execute monitoring task |
| POST | `/monitoring/start-monitoring-task` | Start monitoring task |
| POST | `/monitoring/stop-monitoring-task` | Stop monitoring task |
| GET | `/monitoring/monitoring-task-status` | Get task status |
| GET | `/monitoring/monitoring-tasks` | Get all monitoring tasks |

#### Alert Management
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/alerts` | Get alert list (supports filtering by status, level, type) |
| GET | `/alerts/{alert_id}` | Get individual alert details |
| PUT | `/alerts/{alert_id}` | Update alert information |
| POST | `/alerts/{alert_id}/resolve` | Resolve alert |
| GET | `/alerts/count/summary` | Get alert summary statistics |

#### System Status
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | Root endpoint |
| GET | `/health` | Health check |

### Request Examples

**Get alert list**:
```bash
curl -X GET "http://localhost:8000/alerts?status=active&level=high&limit=10"
```

**Create KPI data**:
```bash
curl -X POST "http://localhost:8000/monitoring/kpi-data" \
  -H "Content-Type: application/json" \
  -d '{"metric_name": "sales", "value": 1500.0, "timestamp": "2024-01-01T10:00:00"}'
```

**Start monitoring task**:
```bash
curl -X POST "http://localhost:8000/monitoring/start-monitoring-task" \
  -H "Content-Type: application/json" \
  -d '{"interval": 300, "task_id": "custom_monitoring"}'
```

## 🔧 Core Module Descriptions

### 1. Monitoring Agent

Handles monitoring logic including data collection, inventory checks, and report generation.

```python
# Main functions
async def fetch_kpi_data(state: Dict[str, Any]) -> Dict[str, Any]:
    """Fetch KPI data"""

async def check_inventory(state: Dict[str, Any]) -> Dict[str, Any]:
    """Check inventory status"""

async def analyze_data(state: Dict[str, Any]) -> Dict[str, Any]:
    """Analyze monitoring data"""

async def predict_analysis(state: Dict[str, Any]) -> Dict[str, Any]:
    """Perform predictive analysis"""

async def generate_report(state: Dict[str, Any]) -> Dict[str, Any]:
    """Generate monitoring report"""
```

### 2. Prediction Analyzer

Performs intelligent predictive analysis based on historical data.

```python
class PredictionAnalyzer:
    def get_historical_kpi_data(self, days: int = 30) -> pd.DataFrame:
        """Get historical KPI data"""
    
    def simple_linear_regression(self, x: np.array, y: np.array) -> tuple:
        """Simple linear regression analysis"""
    
    def predict_sales(self, days: int = 7) -> Dict[str, Any]:
        """Sales prediction"""
    
    def predict_inventory_demand(self, product_id: int = None, days: int = 7) -> Dict[str, Any]:
        """Inventory demand prediction"""
    
    def generate_prediction_report(self) -> Dict[str, Any]:
        """Generate prediction report"""
```

### 3. Alert Manager

Unified alert management interface.

```python
class AlertManager:
    def get_alerts(self, status=None, level=None, alert_type=None, limit=100, offset=0):
        """Get alert list"""
    
    def get_alert(self, alert_id):
        """Get individual alert"""
    
    def create_alert(self, alert_data):
        """Create alert"""
    
    def update_alert(self, alert_id, status=None, resolved_by=None, resolution_note=None):
        """Update alert"""
    
    def delete_alert(self, alert_id):
        """Delete alert"""
```

### 4. Monitoring Scheduler

Manages starting, stopping, and querying monitoring task status.

```python
class MonitoringScheduler:
    def start_monitoring_task(self, interval: int = 300, task_id: str = "default_monitoring"):
        """Start monitoring task"""
    
    def stop_monitoring_task(self, task_id: str = "default_monitoring"):
        """Stop monitoring task"""
    
    def get_task_status(self, task_id: str = "default_monitoring"):
        """Get task status"""
    
    def get_all_tasks(self):
        """Get all tasks"""
    
    def shutdown(self):
        """Shutdown scheduler"""
```

## 🎯 Alert Types and Levels

### Alert Status (AlertStatus)
- `active`: Active
- `resolved`: Resolved
- `pending`: Pending

### Alert Level (AlertLevel)
- `critical`: Critical
- `high`: High
- `medium`: Medium
- `low`: Low

### Alert Type (AlertType)
- `inventory`: Inventory alert
- `performance`: Performance alert
- `error`: Error alert
- `security`: Security alert

## 📊 Monitoring Reports

The system supports automatic generation of two types of reports:

1. **Monitoring Report**: Contains real-time monitoring data and analysis results
2. **Prediction Report**: Predictive analysis report based on historical data

## 🔒 Security Features

- Input data validation
- Secure database connections
- Asynchronous task isolation
- Error handling and logging

## 🤝 Contribution Guidelines

1. Fork this repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Create a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 📞 Contact

- Project URL: https://gitee.com/hem-haw-haw-haw/ai-monitoring-backend
- Feedback: Please submit issues on the project's Issue page

---

**Technical Support**: Built on FastAPI + SQLAlchemy, providing complete API interfaces and auto-generated documentation.