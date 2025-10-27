from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import json

db = SQLAlchemy()

class User(db.Model):
    """用户表"""
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=True, index=True)
    role = db.Column(db.String(20), nullable=False, default='user')  # user, admin
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_login = db.Column(db.DateTime)
    is_active = db.Column(db.Boolean, default=True)
    
    # 关系
    image_records = db.relationship('ImageRecord', backref='user', lazy=True)
    qa_histories = db.relationship('QAHistory', backref='user', lazy=True)
    
    def __repr__(self):
        return f'<User {self.username}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'role': self.role,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'last_login': self.last_login.isoformat() if self.last_login else None,
            'is_active': self.is_active
        }

class ImageRecord(db.Model):
    """图片记录表"""
    __tablename__ = 'image_records'
    
    id = db.Column(db.Integer, primary_key=True)
    filename = db.Column(db.String(255), nullable=False)  # 存储的文件名
    original_filename = db.Column(db.String(255), nullable=False)  # 原始文件名
    file_path = db.Column(db.String(500), nullable=False)  # 文件路径
    file_size = db.Column(db.Integer, nullable=False)  # 文件大小(字节)
    upload_time = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    
    # 图片元数据
    image_width = db.Column(db.Integer)
    image_height = db.Column(db.Integer)
    image_format = db.Column(db.String(10))  # JPEG, PNG等
    
    # 关系
    classification_results = db.relationship('ClassificationResult', backref='image', lazy=True)
    
    def __repr__(self):
        return f'<ImageRecord {self.filename}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'filename': self.filename,
            'original_filename': self.original_filename,
            'file_size': self.file_size,
            'upload_time': self.upload_time.isoformat() if self.upload_time else None,
            'user_id': self.user_id,
            'image_width': self.image_width,
            'image_height': self.image_height,
            'image_format': self.image_format
        }

class ClassificationResult(db.Model):
    """分类结果表"""
    __tablename__ = 'classification_results'
    
    id = db.Column(db.Integer, primary_key=True)
    image_id = db.Column(db.Integer, db.ForeignKey('image_records.id'), nullable=False, index=True)
    predicted_class = db.Column(db.String(50), nullable=False, index=True)  # 预测类别
    confidence = db.Column(db.Float, nullable=False)  # 置信度
    inference_time = db.Column(db.Float, nullable=False)  # 推理时间(ms)
    total_response_time = db.Column(db.Float)  # 总响应时间(ms)
    model_version = db.Column(db.String(50), default='v1.0')  # 模型版本
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    
    # 详细结果(JSON格式存储)
    detailed_results = db.Column(db.Text)  # 存储完整的分类结果JSON
    
    def __repr__(self):
        return f'<ClassificationResult {self.predicted_class}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'image_id': self.image_id,
            'predicted_class': self.predicted_class,
            'confidence': self.confidence,
            'inference_time': self.inference_time,
            'total_response_time': self.total_response_time,
            'model_version': self.model_version,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'detailed_results': json.loads(self.detailed_results) if self.detailed_results else None
        }
    
    def set_detailed_results(self, results_dict):
        """设置详细结果"""
        self.detailed_results = json.dumps(results_dict, ensure_ascii=False)
    
    def get_detailed_results(self):
        """获取详细结果"""
        if self.detailed_results:
            return json.loads(self.detailed_results)
        return None

class QAHistory(db.Model):
    """问答历史表"""
    __tablename__ = 'qa_histories'
    
    id = db.Column(db.Integer, primary_key=True)
    question = db.Column(db.Text, nullable=False)  # 问题内容
    answer = db.Column(db.Text, nullable=False)  # 回答内容
    response_time = db.Column(db.Float, nullable=False)  # 响应时间(ms)
    model_used = db.Column(db.String(50), default='deepseek')  # 使用的模型
    sources = db.Column(db.Text)  # 引用来源(JSON格式)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    
    # 质量评估
    user_rating = db.Column(db.Integer)  # 用户评分(1-5)
    is_helpful = db.Column(db.Boolean)  # 是否有帮助
    
    def __repr__(self):
        return f'<QAHistory {self.id}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'question': self.question,
            'answer': self.answer,
            'response_time': self.response_time,
            'model_used': self.model_used,
            'sources': json.loads(self.sources) if self.sources else [],
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'user_id': self.user_id,
            'user_rating': self.user_rating,
            'is_helpful': self.is_helpful
        }
    
    def set_sources(self, sources_list):
        """设置引用来源"""
        self.sources = json.dumps(sources_list, ensure_ascii=False)
    
    def get_sources(self):
        """获取引用来源"""
        if self.sources:
            return json.loads(self.sources)
        return []

class SystemLog(db.Model):
    """系统日志表"""
    __tablename__ = 'system_logs'
    
    id = db.Column(db.Integer, primary_key=True)
    level = db.Column(db.String(10), nullable=False, index=True)  # INFO, WARNING, ERROR
    message = db.Column(db.Text, nullable=False)
    module = db.Column(db.String(50), index=True)  # 模块名称
    function = db.Column(db.String(50))  # 函数名称
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    ip_address = db.Column(db.String(45))  # 支持IPv6
    user_agent = db.Column(db.String(500))
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    
    # 额外数据(JSON格式)
    extra_data = db.Column(db.Text)
    
    def __repr__(self):
        return f'<SystemLog {self.level}: {self.message[:50]}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'level': self.level,
            'message': self.message,
            'module': self.module,
            'function': self.function,
            'user_id': self.user_id,
            'ip_address': self.ip_address,
            'user_agent': self.user_agent,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'extra_data': json.loads(self.extra_data) if self.extra_data else None
        }

class PerformanceMetric(db.Model):
    """性能指标表"""
    __tablename__ = 'performance_metrics'
    
    id = db.Column(db.Integer, primary_key=True)
    metric_name = db.Column(db.String(50), nullable=False, index=True)  # 指标名称
    metric_value = db.Column(db.Float, nullable=False)  # 指标值
    metric_unit = db.Column(db.String(20))  # 单位(ms, %, MB等)
    category = db.Column(db.String(30), index=True)  # 分类(api, model, database等)
    recorded_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    
    # 关联信息
    related_id = db.Column(db.Integer)  # 关联的记录ID
    related_type = db.Column(db.String(30))  # 关联的记录类型
    
    def __repr__(self):
        return f'<PerformanceMetric {self.metric_name}: {self.metric_value}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'metric_name': self.metric_name,
            'metric_value': self.metric_value,
            'metric_unit': self.metric_unit,
            'category': self.category,
            'recorded_at': self.recorded_at.isoformat() if self.recorded_at else None,
            'related_id': self.related_id,
            'related_type': self.related_type
        }

def init_db(app):
    """初始化数据库"""
    db.init_app(app)
    
    with app.app_context():
        # 创建所有表
        db.create_all()
        
        # 创建索引
        create_indexes()
        
        print("Database initialized successfully!")

def create_indexes():
    """创建额外的索引以优化查询性能"""
    try:
        # 复合索引
        db.engine.execute("""
            CREATE INDEX IF NOT EXISTS idx_classification_class_time 
            ON classification_results(predicted_class, created_at)
        """)
        
        db.engine.execute("""
            CREATE INDEX IF NOT EXISTS idx_qa_user_time 
            ON qa_histories(user_id, created_at)
        """)
        
        db.engine.execute("""
            CREATE INDEX IF NOT EXISTS idx_image_user_time 
            ON image_records(user_id, upload_time)
        """)
        
        db.engine.execute("""
            CREATE INDEX IF NOT EXISTS idx_performance_category_time 
            ON performance_metrics(category, recorded_at)
        """)
        
        print("Database indexes created successfully!")
        
    except Exception as e:
        print(f"Error creating indexes: {e}")

def get_db_stats():
    """获取数据库统计信息"""
    try:
        stats = {
            'users': User.query.count(),
            'images': ImageRecord.query.count(),
            'classifications': ClassificationResult.query.count(),
            'qa_records': QAHistory.query.count(),
            'system_logs': SystemLog.query.count(),
            'performance_metrics': PerformanceMetric.query.count()
        }
        return stats
    except Exception as e:
        print(f"Error getting database stats: {e}")
        return {}