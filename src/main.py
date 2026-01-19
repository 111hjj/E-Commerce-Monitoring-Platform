from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .api import router as api_router
from .models.database import engine, Base

# 创建所有数据库表
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="AI 监测自主工作流平台",
    description="基于 LangGraph 的电商运营健康度自主监测系统",
    version="1.0.0",
    debug=True
)

# 配置CORS中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产环境中应配置具体域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    # 允许设置任意跨域请求头
    allow_origin_regex=r"https?://.*",
)

# 包含API路由
app.include_router(api_router, prefix="/api/v1")

@app.get("/")
def read_root():
    return {
        "message": "AI 监测自主工作流平台 API",
        "status": "running",
        "version": app.version
    }

@app.get("/health")
def health_check():
    """健康检查端点"""
    return {
        "status": "healthy",
        "service": "AI Monitoring Platform API"
    }