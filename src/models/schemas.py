from pydantic import BaseModel
from datetime import datetime
from typing import Optional

class KPIDataBase(BaseModel):
    date: datetime
    orders: int
    revenue: float
    conversion_rate: float
    inventory_turnover: float
    customer_service_response_time: float

class KPIDataCreate(KPIDataBase):
    pass

class KPIData(KPIDataBase):
    id: int
    created_at: datetime
    
    class Config:
        orm_mode = True

class InventoryAlertBase(BaseModel):
    product_id: int
    product_name: str
    current_stock: int
    safety_threshold: int
    is_resolved: bool = False

class InventoryAlertCreate(InventoryAlertBase):
    pass

class InventoryAlert(InventoryAlertBase):
    id: int
    created_at: datetime
    resolved_at: Optional[datetime] = None
    
    class Config:
        orm_mode = True

class MonitoringReportBase(BaseModel):
    report_date: datetime
    status: str
    summary: str
    details: str
    recommendations: str

class MonitoringReportCreate(MonitoringReportBase):
    pass

class MonitoringReport(MonitoringReportBase):
    id: int
    created_at: datetime
    
    class Config:
        orm_mode = True
