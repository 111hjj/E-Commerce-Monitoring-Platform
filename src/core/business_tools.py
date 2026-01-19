"""
合并后的业务工具
包含告警管理和KPI工具相关的所有功能
"""

from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from ..models.database import SessionLocal
from ..models.combined import KPIData, InventoryAlert, Alert, AlertStatus, AlertLevel, AlertType

# KPI工具函数
def query_kpi_data(date_range: str):
    """AI 调用此工具来获取订单量、销售额等数据"""
    db = SessionLocal()
    if date_range == "yesterday":
        yesterday = datetime.now() - timedelta(days=1)
        start_date = yesterday.replace(hour=0, minute=0, second=0, microsecond=0)
        end_date = yesterday.replace(hour=23, minute=59, second=59, microsecond=999999)
    else:
        yesterday = datetime.now() - timedelta(days=1)
        start_date = yesterday.replace(hour=0, minute=0, second=0, microsecond=0)
        end_date = yesterday.replace(hour=23, minute=59, second=59, microsecond=999999)
    
    kpi_data = db.query(KPIData).filter(
        KPIData.date >= start_date,
        KPIData.date <= end_date
    ).all()
    
    result = []
    for data in kpi_data:
        result.append({
            "date": data.date.isoformat(),
            "orders": data.orders,
            "revenue": data.revenue,
            "conversion_rate": data.conversion_rate,
            "inventory_turnover": data.inventory_turnover,
            "customer_service_response_time": data.customer_service_response_time
        })
    
    db.close()
    return result if result else {"message": "No KPI data found for the specified date range"}

def check_inventory_alert():
    """AI 调用此工具来扫描低库存商品"""
    db = SessionLocal()
    alerts = db.query(InventoryAlert).filter(
        InventoryAlert.is_resolved == False,
        InventoryAlert.current_stock < InventoryAlert.safety_threshold
    ).all()
    
    result = []
    for alert in alerts:
        result.append({
            "product_id": alert.product_id,
            "product_name": alert.product_name,
            "current_stock": alert.current_stock,
            "safety_threshold": alert.safety_threshold,
            "id": alert.id
        })
    
    db.close()
    return result if result else {"message": "No inventory alerts found"}

# 告警管理器类
class AlertManager:
    """告警管理器，负责告警的创建、查询、更新和删除"""
    
    def __init__(self):
        self.db = SessionLocal()
    
    def __enter__(self):
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.db.close()
    
    def get_alerts(self, status=None, level=None, alert_type=None, limit=100, offset=0):
        """获取告警列表"""
        query = self.db.query(Alert)
        
        if status:
            query = query.filter(Alert.status == status)
        if level:
            query = query.filter(Alert.level == level)
        if alert_type:
            query = query.filter(Alert.type == alert_type)
        
        alerts = query.offset(offset).limit(limit).all()
        return alerts
    
    def get_alert(self, alert_id):
        """根据ID获取单个告警"""
        return self.db.query(Alert).filter(Alert.id == alert_id).first()
    
    def create_alert(self, alert_data):
        """创建新告警"""
        alert = Alert(**alert_data)
        self.db.add(alert)
        self.db.commit()
        self.db.refresh(alert)
        return alert
    
    def update_alert(self, alert_id, status=None, resolved_by=None, resolution_note=None):
        """更新告警信息"""
        alert = self.db.query(Alert).filter(Alert.id == alert_id).first()
        if not alert:
            return None
        
        if status:
            alert.status = status
            if status == AlertStatus.RESOLVED and not alert.resolved_at:
                alert.resolved_at = datetime.now()
        
        if resolved_by:
            alert.resolved_by = resolved_by
        if resolution_note:
            alert.resolution_note = resolution_note
        
        alert.updated_at = datetime.now()
        self.db.commit()
        self.db.refresh(alert)
        return alert
    
    def delete_alert(self, alert_id):
        """删除告警"""
        alert = self.db.query(Alert).filter(Alert.id == alert_id).first()
        if not alert:
            return None
        
        self.db.delete(alert)
        self.db.commit()
        return True

# 实例化告警管理器
alert_manager = AlertManager()
