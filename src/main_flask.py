from flask import Flask, jsonify
from flask_cors import CORS
from api import init_app as init_api
from models.database import engine, Base
from core.scheduler import start_scheduler

# 创建所有数据库表
Base.metadata.create_all(bind=engine)

# 创建Flask应用
app = Flask(__name__)
app.config.update({
    'DEBUG': True,
    'JSON_SORT_KEYS': False
})

# 配置CORS中间件
CORS(app, resources={r"/*": {"origins": "*"}})

# 初始化API路由
init_api(app)

# 启动定时任务
start_scheduler()

# 根路径
@app.route('/')
def read_root():
    return jsonify({
        "message": "AI 监测自主工作流平台 API",
        "status": "running",
        "version": "1.0.0"
    })

# 健康检查端点
@app.route('/health')
def health_check():
    return jsonify({
        "status": "healthy",
        "service": "AI Monitoring Platform API"
    })

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8000, debug=True)
