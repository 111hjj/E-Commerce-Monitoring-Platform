"""
预测分析模块
基于历史数据进行销售预测、库存需求预测等
"""

from typing import Dict, List, Any
import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from ..core.kpi_tools import query_kpi_data
from ..models.database import SessionLocal
from ..models.monitoring import KPIData
from ..core.settings import settings

class PredictionAnalyzer:
    """
    预测分析器
    基于历史数据进行销售预测、库存需求预测等
    """
    
    def __init__(self):
        self.db = SessionLocal()
    
    def __del__(self):
        self.db.close()
    
    def get_historical_kpi_data(self, days: int = 30) -> pd.DataFrame:
        """
        获取历史KPI数据
        
        Args:
            days: 获取最近多少天的数据
        
        Returns:
            pd.DataFrame: 历史KPI数据
        """
        # 计算起始日期
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        # 从数据库获取数据
        kpi_data = self.db.query(KPIData).filter(
            KPIData.date >= start_date
        ).order_by(KPIData.date).all()
        
        # 转换为DataFrame
        if kpi_data:
            df = pd.DataFrame([{
                'date': kpi.date,
                'orders': kpi.orders,
                'revenue': kpi.revenue,
                'conversion_rate': kpi.conversion_rate,
                'inventory_turnover': kpi.inventory_turnover,
                'customer_service_response_time': kpi.customer_service_response_time
            } for kpi in kpi_data])
            return df
        else:
            return pd.DataFrame()
    
    def simple_linear_regression(self, x: np.array, y: np.array) -> tuple:
        """
        简单线性回归
        
        Args:
            x: 自变量
            y: 因变量
        
        Returns:
            tuple: (斜率, 截距)
        """
        n = len(x)
        if n < 2:
            return 0, 0
        
        x_mean = np.mean(x)
        y_mean = np.mean(y)
        
        numerator = np.sum((x - x_mean) * (y - y_mean))
        denominator = np.sum((x - x_mean) ** 2)
        
        if denominator == 0:
            return 0, y_mean
        
        slope = numerator / denominator
        intercept = y_mean - slope * x_mean
        
        return slope, intercept
    
    def predict_sales(self, days: int = 7) -> Dict[str, Any]:
        """
        预测未来销售额
        
        Args:
            days: 预测未来多少天
        
        Returns:
            Dict[str, Any]: 预测结果
        """
        # 获取历史数据
        df = self.get_historical_kpi_data(days=60)
        if df.empty:
            return {
                "status": "error",
                "message": "缺少历史数据",
                "predictions": []
            }
        
        # 准备数据
        df['date_num'] = (df['date'] - df['date'].min()).dt.days
        x = df['date_num'].values
        y = df['revenue'].values
        
        # 简单线性回归预测
        slope, intercept = self.simple_linear_regression(x, y)
        
        # 预测未来几天
        last_date = df['date'].max()
        predictions = []
        
        for i in range(1, days + 1):
            future_date = last_date + timedelta(days=i)
            future_date_num = (future_date - df['date'].min()).dt.days
            predicted_revenue = slope * future_date_num + intercept
            
            # 确保预测值为正数
            predicted_revenue = max(0, predicted_revenue)
            
            predictions.append({
                "date": future_date.strftime("%Y-%m-%d"),
                "predicted_revenue": round(predicted_revenue, 2),
                "confidence": "medium"  # 基于简单模型，置信度为中等
            })
        
        return {
            "status": "success",
            "message": f"成功预测未来 {days} 天销售额",
            "predictions": predictions,
            "model": "simple_linear_regression",
            "training_days": 60
        }
    
    def predict_inventory_demand(self, product_id: int = None, days: int = 7) -> Dict[str, Any]:
        """
        预测库存需求
        
        Args:
            product_id: 产品ID，None表示所有产品
            days: 预测未来多少天
        
        Returns:
            Dict[str, Any]: 预测结果
        """
        # 简化实现：基于库存周转率预测
        kpi_data = query_kpi_data("yesterday")
        if not kpi_data:
            return {
                "status": "error",
                "message": "缺少KPI数据",
                "predictions": []
            }
        
        # 获取最新的库存周转率
        latest_kpi = kpi_data[0]
        inventory_turnover = latest_kpi.get("inventory_turnover", 1.0)
        
        # 基于库存周转率预测需求
        # 简化公式：日需求 = 平均库存 * 周转率 / 30
        avg_daily_demand = inventory_turnover / 30
        
        predictions = []
        current_date = datetime.now()
        
        for i in range(1, days + 1):
            future_date = current_date + timedelta(days=i)
            predicted_demand = avg_daily_demand * (1 + (i - 1) * 0.05)  # 假设需求每天增长5%
            
            predictions.append({
                "date": future_date.strftime("%Y-%m-%d"),
                "predicted_demand": round(predicted_demand, 2),
                "inventory_turnover": inventory_turnover,
                "confidence": "low"  # 基于简化模型，置信度为低
            })
        
        return {
            "status": "success",
            "message": f"成功预测未来 {days} 天库存需求",
            "predictions": predictions,
            "model": "inventory_turnover_based",
            "inventory_turnover": inventory_turnover
        }
    
    def generate_prediction_report(self) -> Dict[str, Any]:
        """
        生成预测分析报告
        
        Returns:
            Dict[str, Any]: 预测报告
        """
        # 预测未来7天销售额
        sales_prediction = self.predict_sales(days=7)
        
        # 预测未来7天库存需求
        inventory_prediction = self.predict_inventory_demand(days=7)
        
        return {
            "status": "success",
            "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "sales_prediction": sales_prediction,
            "inventory_prediction": inventory_prediction,
            "summary": {
                "total_predicted_sales": sum(p["predicted_revenue"] for p in sales_prediction["predictions"]),
                "avg_daily_demand": sum(p["predicted_demand"] for p in inventory_prediction["predictions"]) / 7 if inventory_prediction["predictions"] else 0,
                "prediction_days": 7
            }
        }

# 创建预测分析器实例
prediction_analyzer = PredictionAnalyzer()
