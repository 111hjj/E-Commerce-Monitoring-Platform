"""
任务调度器模块
负责管理实时监测任务的调度、执行和状态跟踪
"""

from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.interval import IntervalTrigger
from apscheduler.jobstores.sqlalchemy import SQLAlchemyJobStore
from apscheduler.executors.pool import ThreadPoolExecutor
from sqlalchemy import create_engine
from ..core.settings import settings
from datetime import datetime

class MonitoringScheduler:
    """监测任务调度器"""
    
    def __init__(self):
        # 创建数据库引擎用于存储任务
        # 使用分开的数据库配置构建URL
        from sqlalchemy import create_engine
        db_url = f"mysql+mysqlconnector://{settings.DB_USER}:{settings.DB_PASSWORD}@{settings.DB_HOST}:{settings.DB_PORT}/{settings.DB_NAME}"
        engine = create_engine(db_url)
        
        # 配置任务存储和执行器
        jobstores = {
            'default': SQLAlchemyJobStore(engine=engine)
        }
        executors = {
            'default': ThreadPoolExecutor(20)
        }
        job_defaults = {
            'coalesce': False,
            'max_instances': 3
        }
        
        # 初始化调度器
        self.scheduler = BackgroundScheduler(
            jobstores=jobstores,
            executors=executors,
            job_defaults=job_defaults,
            timezone='Asia/Shanghai'
        )
        
        # 启动调度器
        self.scheduler.start()
    
    def start_monitoring_task(self, interval: int = 300, task_id: str = "default_monitoring"):
        """
        启动监测任务
        
        Args:
            interval: 监测间隔（秒）
            task_id: 任务ID
        """
        # 检查任务是否已存在
        if self.scheduler.get_job(task_id):
            self.scheduler.reschedule_job(
                job_id=task_id,
                trigger=IntervalTrigger(seconds=interval)
            )
            return {"status": "updated", "job_id": task_id}
        
        # 添加新任务
        from ..brain.monitoring_agent import run_monitoring_sync
        
        job = self.scheduler.add_job(
            run_monitoring_sync,
            trigger=IntervalTrigger(seconds=interval),
            id=task_id,
            name=f"监测任务 - {task_id}",
            replace_existing=True
        )
        
        return {"status": "started", "job_id": job.id}
    
    def stop_monitoring_task(self, task_id: str = "default_monitoring"):
        """
        停止监测任务
        
        Args:
            task_id: 任务ID
        """
        if self.scheduler.get_job(task_id):
            self.scheduler.remove_job(task_id)
            return {"status": "stopped", "job_id": task_id}
        else:
            return {"status": "not_found", "job_id": task_id}
    
    def get_task_status(self, task_id: str = "default_monitoring"):
        """
        获取任务状态
        
        Args:
            task_id: 任务ID
        """
        job = self.scheduler.get_job(task_id)
        if job:
            return {
                "status": "running",
                "job_id": job.id,
                "name": job.name,
                "next_run_time": job.next_run_time.isoformat() if job.next_run_time else None,
                "trigger": str(job.trigger)
            }
        else:
            return {"status": "stopped", "job_id": task_id}
    
    def get_all_tasks(self):
        """
        获取所有任务列表
        """
        jobs = self.scheduler.get_jobs()
        return [{
            "job_id": job.id,
            "name": job.name,
            "status": "running",
            "next_run_time": job.next_run_time.isoformat() if job.next_run_time else None,
            "trigger": str(job.trigger)
        } for job in jobs]
    
    def shutdown(self):
        """
        关闭调度器
        """
        if self.scheduler.running:
            self.scheduler.shutdown()

# 创建调度器实例
scheduler = MonitoringScheduler()