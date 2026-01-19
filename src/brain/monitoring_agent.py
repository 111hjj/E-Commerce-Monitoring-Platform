from langgraph.graph import StateGraph, END
from langchain_zhipu import ChatZhipuAI
from langchain.prompts import ChatPromptTemplate
from typing import Dict, Any, List
from ..core.business_tools import query_kpi_data, check_inventory_alert
from ..core.settings import settings
from sqlalchemy.orm import Session
from ..models.database import SessionLocal
from ..models.combined import KPIData, InventoryAlert, MonitoringReport

# 定义AI监测工作流的状态类
class MonitoringState:
    def __init__(self):
        self.kpi_data: List[Dict[str, Any]] = []
        self.inventory_alerts: List[Dict[str, Any]] = []
        self.analysis_result: str = ""
        self.prediction_result: Dict[str, Any] = {}
        self.report: str = ""
        self.status: str = "pending"  # pending, analyzing, predicting, reporting, completed, error
    
    def to_dict(self) -> Dict[str, Any]:
        """将状态转换为字典，用于LangGraph的状态管理"""
        return {
            "kpi_data": self.kpi_data,
            "inventory_alerts": self.inventory_alerts,
            "analysis_result": self.analysis_result,
            "prediction_result": self.prediction_result,
            "report": self.report,
            "status": self.status
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "MonitoringState":
        """从字典创建状态实例"""
        state = cls()
        state.kpi_data = data.get("kpi_data", [])
        state.inventory_alerts = data.get("inventory_alerts", [])
        state.analysis_result = data.get("analysis_result", "")
        state.prediction_result = data.get("prediction_result", {})
        state.report = data.get("report", "")
        state.status = data.get("status", "pending")
        return state

# 初始化大语言模型
llm = ChatZhipuAI(
    api_key=settings.ZHIPU_API_KEY,
    model=settings.ZHIPU_MODEL,
    timeout=30,  # 增加AI调用超时时间到30秒
    temperature=0.5  # 设置适当的温度，平衡创造性和稳定性
)

# 工作流节点：获取KPI数据
async def fetch_kpi_data(state: Dict[str, Any]) -> Dict[str, Any]:
    """从数据库获取KPI数据，并生成新的动态数据"""
    state_obj = MonitoringState.from_dict(state)
    # 从数据库获取现有数据
    existing_data = query_kpi_data("yesterday")
    
    # 生成新的动态KPI数据
    import random
    from datetime import datetime, timedelta
    db = SessionLocal()
    # 生成今天的动态数据
    today = datetime.now()
    # 基于现有数据生成动态变化
    if isinstance(existing_data, list) and existing_data:
        # 获取最新数据作为基础
        latest_data = existing_data[-1] if isinstance(existing_data[-1], dict) else existing_data[-1].to_dict()
        
        # 生成动态变化，使用更大的随机范围，确保数据差异明显
        # 订单量使用更大的波动范围，让进度条长度有明显差异
        new_orders = max(500, int(latest_data['orders'] * (0.3 + random.random() * 1.4)))
        # 其他指标也使用更大的波动范围
        new_revenue = latest_data['revenue'] * (0.3 + random.random() * 1.4)
        new_conversion_rate = latest_data['conversion_rate'] * (0.3 + random.random() * 1.4)
        new_inventory_turnover = latest_data['inventory_turnover'] * (0.3 + random.random() * 1.4)
        new_customer_response = latest_data['customer_service_response_time'] * (0.3 + random.random() * 1.4)
    else:
        # 如果没有现有数据，生成随机数据
        new_orders = random.randint(800, 1500)
        new_revenue = random.uniform(30000.0, 60000.0)
        new_conversion_rate = random.uniform(0.01, 0.05)
        new_inventory_turnover = random.uniform(1.0, 5.0)
        new_customer_response = random.uniform(5.0, 30.0)
    
    # 创建新的KPI数据记录
    new_kpi = KPIData(
        date=today,
        orders=new_orders,
        revenue=round(new_revenue, 2),
        conversion_rate=round(new_conversion_rate, 4),
        inventory_turnover=round(new_inventory_turnover, 2),
        customer_service_response_time=round(new_customer_response, 1)
    )
    db.add(new_kpi)
    db.commit()
    db.refresh(new_kpi)
    db.close()
    
    # 重新获取包含新数据的数据
    state_obj.kpi_data = query_kpi_data("yesterday")
    state_obj.status = "analyzing"
    return state_obj.to_dict()

# 工作流节点：检查库存告警
async def check_inventory(state: Dict[str, Any]) -> Dict[str, Any]:
    """检查库存告警"""
    state_obj = MonitoringState.from_dict(state)
    
    # 生成动态库存告警数据
    import random
    from datetime import datetime
    db = SessionLocal()
    # 获取现有库存数据
    existing_alerts = db.query(InventoryAlert).all()
    existing_products = set(alert.product_id for alert in existing_alerts)
    
    # 如果现有产品少于5个，生成新的库存告警
    if len(existing_products) < 5:
        # 产品列表模板
        products = [
            {"id": 201, "name": "智能手机 X", "stock_range": (10, 100), "threshold_range": (150, 200)},
            {"id": 202, "name": "无线耳机 Pro", "stock_range": (20, 150), "threshold_range": (200, 250)},
            {"id": 203, "name": "智能手表 Lite", "stock_range": (30, 200), "threshold_range": (250, 300)},
            {"id": 204, "name": "平板电脑 Air", "stock_range": (15, 80), "threshold_range": (120, 180)},
            {"id": 205, "name": "游戏笔记本 Pro", "stock_range": (5, 50), "threshold_range": (80, 120)},
            {"id": 206, "name": "智能音箱 Max", "stock_range": (40, 250), "threshold_range": (300, 350)},
            {"id": 207, "name": "无线充电器 Ultra", "stock_range": (50, 300), "threshold_range": (350, 400)}
        ]
        
        # 随机选择一些新产品生成告警
        selected_products = random.sample(products, k=random.randint(2, 5))
        for product in selected_products:
            if product["id"] not in existing_products:
                # 生成随机库存数据
                current_stock = random.randint(*product["stock_range"])
                safety_threshold = random.randint(*product["threshold_range"])
                
                # 创建新的库存告警
                new_alert = InventoryAlert(
                    product_id=product["id"],
                    product_name=product["name"],
                    current_stock=current_stock,
                    safety_threshold=safety_threshold,
                    is_resolved=False,
                    created_at=datetime.now()
                )
                db.add(new_alert)
                existing_products.add(product["id"])
        
        db.commit()
    
    # 同时更新现有产品的库存数据（随机变化）
    for alert in existing_alerts:
        # 50%概率更新库存数据
        if random.random() < 0.5:
            # 库存变化范围在-10%到+10%之间
            stock_change = int(alert.current_stock * (random.random() * 0.2 - 0.1))
            new_stock = max(0, alert.current_stock + stock_change)
            alert.current_stock = new_stock
            
            # 如果库存低于阈值，确保is_resolved为False
            if new_stock < alert.safety_threshold:
                alert.is_resolved = False
    
    db.commit()
    db.close()
    
    # 获取更新后的库存告警
    state_obj.inventory_alerts = check_inventory_alert()
    return state_obj.to_dict()

# 工作流节点：数据分析
async def analyze_data(state: Dict[str, Any]) -> Dict[str, Any]:
    """分析收集的数据并确定是否存在问题"""
    state_obj = MonitoringState.from_dict(state)
    
    # 使用大语言模型进行数据分析
    prompt = ChatPromptTemplate.from_template("""
    你是一位专业的电商运营健康监测AI助手，请分析以下数据：
    
    KPI数据（昨日）：
    {kpi_data}
    
    库存告警：
    {inventory_alerts}
    
    请提供：
    1. 整体健康状况总结
    2. 检测到的任何问题或异常
    3. 问题的根本原因分析
    4. 具体的改进建议
    
    请以结构化分析的形式输出你的结论。
    """)
    
    # 格式化数据用于提示词
    formatted_kpi = str(state_obj.kpi_data) if state_obj.kpi_data else "无数据"
    formatted_alerts = str(state_obj.inventory_alerts) if state_obj.inventory_alerts else "无告警"
    
    # 生成分析结果
    response = await llm.ainvoke(prompt.format(
        kpi_data=formatted_kpi,
        inventory_alerts=formatted_alerts
    ))
    state_obj.analysis_result = response.content
    
    state_obj.status = "predicting"
    return state_obj.to_dict()

# 工作流节点：预测分析
async def predict_analysis(state: Dict[str, Any]) -> Dict[str, Any]:
    """基于历史数据进行预测分析"""
    state_obj = MonitoringState.from_dict(state)
    
    # 导入预测分析模块
    from ..brain.prediction_analyzer import prediction_analyzer
    
    # 生成预测报告
    prediction_report = prediction_analyzer.generate_prediction_report()
    
    # 将预测结果添加到状态
    state_obj.prediction_result = prediction_report
    
    return state_obj.to_dict()

# 工作流节点：生成报告
async def generate_report(state: Dict[str, Any]) -> Dict[str, Any]:
    """基于分析结果生成综合报告"""
    state_obj = MonitoringState.from_dict(state)
    
    # 使用大语言模型生成报告，包含预测分析结果
    prompt = ChatPromptTemplate.from_template("""
    基于以下分析结果和预测分析，请生成一份专业的电商运营健康度监测报告：
    
    分析结果：
    {analysis_result}
    
    预测分析：
    {prediction_result}
    
    报告应包括：
    1. 执行摘要
    2. 关键指标概览
    3. 问题与异常
    4. 根本原因分析
    5. 预测分析（未来7天趋势）
    6. 改进建议
    7. 行动计划
    
    请以清晰、专业的方式格式化报告，适合业务利益相关者阅读。
    """)
    
    response = await llm.ainvoke(prompt.format(
        analysis_result=state_obj.analysis_result,
        prediction_result=str(state_obj.prediction_result)
    ))
    state_obj.report = response.content
    
    state_obj.status = "completed"
    
    # 保存报告到数据库
    db = SessionLocal()

    from datetime import datetime
    
    db_report = MonitoringReport(
        report_date=datetime.now(),
        status="completed",
        summary=state_obj.report.split('\n')[0].replace('# ', '').replace('#', '') if state_obj.report else "监测报告",
        details=state_obj.report,
        recommendations=state_obj.analysis_result.split('## 3. 改进建议')[1] if '## 3. 改进建议' in state_obj.analysis_result else "无建议"
    )
    db.add(db_report)
    db.commit()
    db.close()
    
    return state_obj.to_dict()

# 创建工作流
graph = StateGraph(dict)

# 添加节点
graph.add_node("fetch_kpi_data", fetch_kpi_data)
graph.add_node("check_inventory", check_inventory)
graph.add_node("analyze_data", analyze_data)
graph.add_node("predict_analysis", predict_analysis)
# 添加预测分析节点
graph.add_node("generate_report", generate_report)

# 设置工作流入口
graph.set_entry_point("fetch_kpi_data")

# 定义工作流边
graph.add_edge("fetch_kpi_data", "check_inventory")
graph.add_edge("check_inventory", "analyze_data")
graph.add_edge("analyze_data", "predict_analysis")  # 分析完成后进行预测
graph.add_edge("predict_analysis", "generate_report")  # 预测完成后生成报告
graph.add_edge("generate_report", END)

# 编译工作流
monitoring_agent = graph.compile()

# 同步版本的监测函数，用于任务调度
import asyncio

def run_monitoring_sync():
    """
    同步版本的监测函数，用于任务调度
    包装异步的monitoring_agent.ainvoke为同步函数
    """
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    
    # 初始化状态
    initial_state = {
        "kpi_data": [],
        "inventory_alerts": [],
        "analysis_result": "",
        "prediction_result": {},
        "report": "",
        "status": "pending"
    }
    
    # 运行工作流
    result = loop.run_until_complete(monitoring_agent.ainvoke(initial_state))
    

    return result