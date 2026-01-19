"""
合并后的API路由
包含监测和告警相关的所有路由
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from ...models.database import get_db
from ...models import monitoring as monitoring_models
from ...models import alert as alert_models
from ...models.schemas import KPIDataResponse, KPIDataCreate, InventoryAlertResponse, MonitoringReportResponse
from ...core.business_tools import query_kpi_data, check_inventory_alert, alert_manager
from ...brain.monitoring_agent import monitoring_agent

router = APIRouter()

# 监测相关路由
@router.get("/monitoring/kpi-data", response_model=List[KPIDataResponse], tags=["monitoring"])
def get_kpi_data(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    kpi_data = db.query(monitoring_models.KPIData).offset(skip).limit(limit).all()
    return kpi_data

@router.post("/monitoring/kpi-data", response_model=KPIDataResponse, tags=["monitoring"])
def create_kpi_data(kpi_data: KPIDataCreate, db: Session = Depends(get_db)):
    db_kpi_data = monitoring_models.KPIData(**kpi_data.dict())
    db.add(db_kpi_data)
    db.commit()
    db.refresh(db_kpi_data)
    return db_kpi_data

@router.get("/monitoring/inventory-alerts", response_model=List[InventoryAlertResponse], tags=["monitoring"])
def get_inventory_alerts(
    skip: int = 0, 
    limit: int = 100, 
    is_resolved: bool = None,  
    db: Session = Depends(get_db)
):
    query = db.query(monitoring_models.InventoryAlert)
    
    if is_resolved is not None:
        query = query.filter(monitoring_models.InventoryAlert.is_resolved == is_resolved)
    
    alerts = query.offset(skip).limit(limit).all()
    return alerts

@router.put("/monitoring/inventory-alerts/{alert_id}/resolve", response_model=InventoryAlertResponse, tags=["monitoring"])
def resolve_inventory_alert(alert_id: int, db: Session = Depends(get_db)):
    alert = db.query(monitoring_models.InventoryAlert).filter(monitoring_models.InventoryAlert.id == alert_id).first()
    if not alert:
        raise HTTPException(status_code=404, detail="库存告警不存在")
    
    if alert.is_resolved:
        raise HTTPException(status_code=400, detail="该告警已经被解决")
    
    alert.is_resolved = True
    from sqlalchemy import func
    alert.resolved_at = func.now()
    db.commit()
    db.refresh(alert)
    return alert

@router.get("/monitoring/reports", response_model=List[MonitoringReportResponse], tags=["monitoring"])
def get_reports(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    reports = db.query(monitoring_models.MonitoringReport).offset(skip).limit(limit).all()
    return reports

@router.post("/monitoring/run-monitoring", response_model=dict, tags=["monitoring"])
async def run_monitoring():
    if not monitoring_agent:
        raise HTTPException(status_code=500, detail="监测工作流未正确初始化")
    
    initial_state = {
        "kpi_data": [],
        "inventory_alerts": [],
        "analysis_result": "",
        "prediction_result": {},
        "report": "",
        "status": "pending"
    }
    
    result = await monitoring_agent.ainvoke(initial_state)
    
    return {
        "status": "success",
        "message": "Monitoring completed successfully",
        "result": result
    }

@router.post("/monitoring/start-monitoring-task", response_model=dict, tags=["monitoring"])
async def start_monitoring_task(request: dict):
    from ...core.scheduler import scheduler
    
    if not scheduler:
        raise HTTPException(status_code=500, detail="任务调度器未初始化")
    
    interval = request.get("interval", 300)
    task_id = request.get("taskId", "default_monitoring")
    
    result = scheduler.start_monitoring_task(interval, task_id)
    
    return {
        "status": "success",
        "message": f"监测任务已{'更新' if result['status'] == 'updated' else '启动'}",
        "data": result
    }

@router.post("/monitoring/stop-monitoring-task", response_model=dict, tags=["monitoring"])
async def stop_monitoring_task(request: dict):
    from ...core.scheduler import scheduler
    
    if not scheduler:
        raise HTTPException(status_code=500, detail="任务调度器未初始化")
    
    task_id = request.get("taskId", "default_monitoring")
    
    result = scheduler.stop_monitoring_task(task_id)
    
    return {
        "status": "success",
        "message": "监测任务已停止",
        "data": result
    }

@router.get("/monitoring/monitoring-task-status", response_model=dict, tags=["monitoring"])
async def get_monitoring_task_status(task_id: str = "default_monitoring"):
    from ...core.scheduler import scheduler
    
    if not scheduler:
        raise HTTPException(status_code=500, detail="任务调度器未初始化")
    
    status = scheduler.get_task_status(task_id)
    
    return {
        "status": "success",
        "data": status
    }

@router.get("/monitoring/monitoring-tasks", response_model=dict, tags=["monitoring"])
async def get_all_monitoring_tasks():
    from ...core.scheduler import scheduler
    
    if not scheduler:
        raise HTTPException(status_code=500, detail="任务调度器未初始化")
    
    tasks = scheduler.get_all_tasks()
    
    return {
        "status": "success",
        "data": tasks,
        "total": len(tasks)
    }

# 告警相关路由
@router.get("/alerts", response_model=dict, tags=["alerts"])
async def get_alerts(
    status: Optional[alert_models.AlertStatus] = Query(None, description="告警状态"),
    level: Optional[alert_models.AlertLevel] = Query(None, description="告警级别"),
    alert_type: Optional[alert_models.AlertType] = Query(None, description="告警类型"),
    limit: int = Query(100, ge=1, le=1000, description="限制数量"),
    offset: int = Query(0, ge=0, description="偏移量"),
    db: Session = Depends(get_db)
):
    alerts = alert_manager.get_alerts(
        status=status,
        level=level,
        alert_type=alert_type,
        limit=limit,
        offset=offset
    )
    
    alert_list = []
    for alert in alerts:
        alert_list.append({
            "id": alert.id,
            "level": alert.level,
            "type": alert.type,
            "title": alert.title,
            "content": alert.content,
            "status": alert.status,
            "source": alert.source,
            "related_id": alert.related_id,
            "created_at": alert.created_at.isoformat() if alert.created_at else None,
            "updated_at": alert.updated_at.isoformat() if alert.updated_at else None,
            "resolved_at": alert.resolved_at.isoformat() if alert.resolved_at else None,
            "resolved_by": alert.resolved_by,
            "resolution_note": alert.resolution_note
        })
    
    return {
        "status": "success",
        "data": alert_list,
        "total": len(alert_list),
        "limit": limit,
        "offset": offset
    }

@router.get("/alerts/{alert_id}", response_model=dict, tags=["alerts"])
async def get_alert(
    alert_id: int,
    db: Session = Depends(get_db)
):
    alert = alert_manager.get_alert(alert_id)
    if not alert:
        raise HTTPException(status_code=404, detail="告警不存在")
    
    return {
        "status": "success",
        "data": {
            "id": alert.id,
            "level": alert.level,
            "type": alert.type,
            "title": alert.title,
            "content": alert.content,
            "status": alert.status,
            "source": alert.source,
            "related_id": alert.related_id,
            "created_at": alert.created_at.isoformat() if alert.created_at else None,
            "updated_at": alert.updated_at.isoformat() if alert.updated_at else None,
            "resolved_at": alert.resolved_at.isoformat() if alert.resolved_at else None,
            "resolved_by": alert.resolved_by,
            "resolution_note": alert.resolution_note
        }
    }

@router.put("/alerts/{alert_id}", response_model=dict, tags=["alerts"])
async def update_alert(
    alert_id: int,
    request: dict,
    db: Session = Depends(get_db)
):
    status = request.get("status")
    resolved_by = request.get("resolved_by")
    resolution_note = request.get("resolution_note")
    
    if status:
        status = alert_models.AlertStatus(status)
    
    alert = alert_manager.update_alert(
        alert_id=alert_id,
        status=status,
        resolved_by=resolved_by,
        resolution_note=resolution_note
    )
    
    if not alert:
        raise HTTPException(status_code=404, detail="告警不存在")
    
    return {
        "status": "success",
        "message": "告警更新成功",
        "data": {
            "id": alert.id,
            "status": alert.status
        }
    }

@router.post("/alerts/{alert_id}/resolve", response_model=dict, tags=["alerts"])
async def resolve_alert(
    alert_id: int,
    request: dict,
    db: Session = Depends(get_db)
):
    resolved_by = request.get("resolved_by")
    resolution_note = request.get("resolution_note")
    
    alert = alert_manager.update_alert(
        alert_id=alert_id,
        status=alert_models.AlertStatus.RESOLVED,
        resolved_by=resolved_by,
        resolution_note=resolution_note
    )
    
    if not alert:
        raise HTTPException(status_code=404, detail="告警不存在")
    
    return {
        "status": "success",
        "message": "告警已解决",
        "data": {
            "id": alert.id,
            "status": alert.status,
            "resolved_at": alert.resolved_at.isoformat() if alert.resolved_at else None
        }
    }

@router.get("/alerts/count/summary", response_model=dict, tags=["alerts"])
async def get_alert_summary(db: Session = Depends(get_db)):
    all_alerts = alert_manager.get_alerts(limit=1000)
    
    status_count = {
        "new": 0,
        "processing": 0,
        "resolved": 0,
        "ignored": 0
    }
    
    level_count = {
        "info": 0,
        "warning": 0,
        "error": 0,
        "critical": 0
    }
    
    for alert in all_alerts:
        if alert.status in status_count:
            status_count[alert.status] += 1
        
        if alert.level in level_count:
            level_count[alert.level] += 1
    
    return {
        "status": "success",
        "data": {
            "total": len(all_alerts),
            "status_count": status_count,
            "level_count": level_count
        }
    }
