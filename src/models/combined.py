"""
合并后的数据模型
包含监测和告警相关的所有模型
"""

from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, Enum, Text, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime
import enum

Base = declarative_base()

# 告警相关枚举
class AlertStatus(str, enum.Enum):
    NEW = "new"
    PROCESSING = "processing"
    RESOLVED = "resolved"
    IGNORED = "ignored"

class AlertLevel(str, enum.Enum):
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"

class AlertType(str, enum.Enum):
    INVENTORY = "inventory"
    KPI = "kpi"
    SYSTEM = "system"
    PREDICTION = "prediction"

# 监测相关模型
class KPIData(Base):
    __tablename__ = "kpi_data"
    
    id = Column(Integer, primary_key=True, index=True)
    date = Column(DateTime, default=datetime.utcnow, index=True)
    orders = Column(Integer, default=0)
    revenue = Column(Float, default=0.0)
    conversion_rate = Column(Float, default=0.0)
    inventory_turnover = Column(Float, default=0.0)
    customer_service_response_time = Column(Float, default=0.0)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class InventoryAlert(Base):
    __tablename__ = "inventory_alerts"
    
    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(String(255), index=True)
    product_name = Column(String(255))
    current_stock = Column(Integer, default=0)
    safety_threshold = Column(Integer, default=0)
    is_resolved = Column(Boolean, default=False)
    resolved_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class MonitoringReport(Base):
    __tablename__ = "monitoring_reports"
    
    id = Column(Integer, primary_key=True, index=True)
    report_type = Column(String(50), index=True)  # daily, weekly, monthly
    generated_at = Column(DateTime, default=datetime.utcnow)
    content = Column(Text)
    status = Column(String(50), default="generated")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

# 告警相关模型
class Alert(Base):
    __tablename__ = "alerts"
    
    id = Column(Integer, primary_key=True, index=True)
    level = Column(Enum(AlertLevel), default=AlertLevel.INFO)
    type = Column(Enum(AlertType), default=AlertType.SYSTEM)
    title = Column(String(255))
    content = Column(Text)
    status = Column(Enum(AlertStatus), default=AlertStatus.NEW)
    source = Column(String(100))
    related_id = Column(String(255), nullable=True)  # 关联的业务ID
    resolved_by = Column(String(100), nullable=True)  # 解决人
    resolution_note = Column(Text, nullable=True)  # 解决说明
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    resolved_at = Column(DateTime, nullable=True)  # 解决时间
