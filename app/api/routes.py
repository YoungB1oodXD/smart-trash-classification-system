from flask import Blueprint, request, jsonify, current_app
import os
import time
import uuid
from werkzeug.utils import secure_filename
from werkzeug.exceptions import RequestEntityTooLarge
import requests
import json
from datetime import datetime

# 导入自定义模块
from app.models.lightweight_classifier import get_classifier
from app.database.models import db, ImageRecord, ClassificationResult, QAHistory, User

# 创建API蓝图
api_bp = Blueprint('api', __name__, url_prefix='/api/v1')

# 配置常量
ALLOWED_EXTENSIONS = {'jpg', 'jpeg', 'png'}
MAX_FILE_SIZE = 5 * 1024 * 1024  # 5MB

def allowed_file(filename):
    """检查文件扩展名是否允许"""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def validate_file_size(file):
    """验证文件大小"""
    file.seek(0, os.SEEK_END)
    size = file.tell()
    file.seek(0)
    return size <= MAX_FILE_SIZE

@api_bp.errorhandler(RequestEntityTooLarge)
def handle_file_too_large(e):
    """处理文件过大错误"""
    return jsonify({
        'success': False,
        'error': 'File too large',
        'message': 'File size must be less than 5MB'
    }), 413

@api_bp.route('/classify_trash', methods=['POST'])
def classify_trash():
    """
    垃圾分类API接口
    输入：multipart/form-data图片文件
    输出：JSON格式识别结果
    响应时间要求：<3s
    """
    start_time = time.time()
    
    try:
        # 验证请求
        if 'file' not in request.files:
            return jsonify({
                'success': False,
                'error': 'No file provided',
                'message': 'Please upload an image file'
            }), 400
        
        file = request.files['file']
        
        if file.filename == '':
            return jsonify({
                'success': False,
                'error': 'No file selected',
                'message': 'Please select a file to upload'
            }), 400
        
        # 验证文件类型和大小
        if not allowed_file(file.filename):
            return jsonify({
                'success': False,
                'error': 'Invalid file type',
                'message': 'Only JPG, JPEG, PNG files are allowed'
            }), 400
        
        if not validate_file_size(file):
            return jsonify({
                'success': False,
                'error': 'File too large',
                'message': 'File size must be less than 5MB'
            }), 413
        
        # 保存文件
        filename = secure_filename(file.filename)
        unique_filename = f"{uuid.uuid4()}_{filename}"
        upload_path = os.path.join(current_app.config['UPLOAD_FOLDER'], unique_filename)
        file.save(upload_path)
        
        # 执行分类
        classifier = get_classifier()
        result = classifier.predict(upload_path)
        
        # 计算总响应时间
        total_time = (time.time() - start_time) * 1000
        
        # 保存到数据库
        try:
            # 记录图片信息
            image_record = ImageRecord(
                filename=unique_filename,
                original_filename=filename,
                file_path=upload_path,
                file_size=os.path.getsize(upload_path)
            )
            db.session.add(image_record)
            db.session.flush()  # 获取ID
            
            # 记录分类结果
            classification_result = ClassificationResult(
                image_id=image_record.id,
                predicted_class=result['class'],
                confidence=result['confidence'],
                inference_time=result['inference_time'],
                total_response_time=total_time
            )
            db.session.add(classification_result)
            db.session.commit()
            
        except Exception as db_error:
            db.session.rollback()
            current_app.logger.error(f"Database error: {db_error}")
        
        # 返回结果
        response_data = {
            'success': True,
            'data': {
                'trash_type': result['class'],
                'confidence': result['confidence'],
                'category_advice': result['category_advice'],
                'disposal_notes': result['disposal_notes'],
                'performance': {
                    'inference_time_ms': result['inference_time'],
                    'total_response_time_ms': round(total_time, 2)
                }
            },
            'timestamp': datetime.utcnow().isoformat()
        }
        
        # 检查响应时间要求
        if total_time > 3000:
            current_app.logger.warning(f"Response time exceeded 3s: {total_time}ms")
        
        return jsonify(response_data), 200
        
    except Exception as e:
        current_app.logger.error(f"Classification error: {e}")
        return jsonify({
            'success': False,
            'error': 'Internal server error',
            'message': 'An error occurred during classification'
        }), 500
    
    finally:
        # 清理临时文件（可选）
        try:
            if 'upload_path' in locals() and os.path.exists(upload_path):
                # 可以选择立即删除或定期清理
                pass
        except:
            pass

@api_bp.route('/ask_eco_question', methods=['POST'])
def ask_eco_question():
    """
    环保知识问答API接口
    输入：JSON格式问题文本
    输出：JSON格式回答
    响应时间要求：<5s
    """
    start_time = time.time()
    
    try:
        # 验证请求
        if not request.is_json:
            return jsonify({
                'success': False,
                'error': 'Invalid content type',
                'message': 'Content-Type must be application/json'
            }), 400
        
        data = request.get_json()
        
        if 'question' not in data or not data['question'].strip():
            return jsonify({
                'success': False,
                'error': 'Missing question',
                'message': 'Please provide a question'
            }), 400
        
        question = data['question'].strip()
        
        # 调用本地LLM服务 (Ollama)
        try:
            llm_response = call_local_llm(question)
            response_time = (time.time() - start_time) * 1000
            
            # 保存问答历史
            try:
                qa_history = QAHistory(
                    question=question,
                    answer=llm_response['answer'],
                    response_time=response_time,
                    model_used=llm_response.get('model', 'deepseek'),
                    sources=json.dumps(llm_response.get('sources', []))
                )
                db.session.add(qa_history)
                db.session.commit()
            except Exception as db_error:
                db.session.rollback()
                current_app.logger.error(f"Database error: {db_error}")
            
            # 返回结果
            response_data = {
                'success': True,
                'data': {
                    'question': question,
                    'answer': llm_response['answer'],
                    'sources': llm_response.get('sources', []),
                    'confidence': llm_response.get('confidence', 0.8),
                    'performance': {
                        'response_time_ms': round(response_time, 2)
                    }
                },
                'timestamp': datetime.utcnow().isoformat()
            }
            
            # 检查响应时间要求
            if response_time > 5000:
                current_app.logger.warning(f"QA response time exceeded 5s: {response_time}ms")
            
            return jsonify(response_data), 200
            
        except Exception as llm_error:
            current_app.logger.error(f"LLM service error: {llm_error}")
            return jsonify({
                'success': False,
                'error': 'LLM service unavailable',
                'message': 'Environmental knowledge service is temporarily unavailable'
            }), 503
    
    except Exception as e:
        current_app.logger.error(f"QA API error: {e}")
        return jsonify({
            'success': False,
            'error': 'Internal server error',
            'message': 'An error occurred while processing your question'
        }), 500

def call_local_llm(question):
    """
    调用本地Ollama LLM服务
    """
    try:
        # Ollama API配置
        ollama_url = "http://localhost:11434/api/generate"
        
        # 构建环保知识问答的提示词
        prompt = f"""
        作为环保专家，请回答以下关于垃圾分类和环保的问题。
        请提供准确、实用的建议，并在可能的情况下引用相关的环保法规或权威资料。
        
        问题：{question}
        
        请按以下格式回答：
        1. 直接回答问题
        2. 提供具体的操作建议
        3. 如有相关法规或标准，请注明来源
        """
        
        payload = {
            "model": "deepseek-r1:7b",  # 或其他已安装的模型
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": 0.3,
                "top_p": 0.9,
                "max_tokens": 500
            }
        }
        
        response = requests.post(
            ollama_url, 
            json=payload, 
            timeout=10,
            headers={'Content-Type': 'application/json'}
        )
        
        if response.status_code == 200:
            result = response.json()
            answer = result.get('response', '抱歉，无法获取回答。')
            
            # 提取可能的引用来源（简化实现）
            sources = extract_sources(answer)
            
            return {
                'answer': answer,
                'sources': sources,
                'model': 'deepseek-r1:7b',
                'confidence': 0.85
            }
        else:
            raise Exception(f"Ollama API error: {response.status_code}")
            
    except requests.exceptions.Timeout:
        raise Exception("LLM service timeout")
    except requests.exceptions.ConnectionError:
        raise Exception("Cannot connect to LLM service")
    except Exception as e:
        raise Exception(f"LLM service error: {str(e)}")

def extract_sources(answer):
    """
    从回答中提取可能的引用来源（简化实现）
    """
    sources = []
    
    # 常见的环保法规和标准关键词
    source_keywords = [
        "《固体废物污染环境防治法》",
        "《城市生活垃圾分类标志》",
        "GB/T 19095",
        "环保部",
        "生态环境部",
        "国家标准"
    ]
    
    for keyword in source_keywords:
        if keyword in answer:
            sources.append({
                'title': keyword,
                'type': 'regulation' if '法' in keyword else 'standard'
            })
    
    return sources

@api_bp.route('/health', methods=['GET'])
def health_check():
    """健康检查接口"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.utcnow().isoformat(),
        'services': {
            'classifier': 'available',
            'database': 'connected',
            'llm': 'checking...'
        }
    }), 200

@api_bp.route('/stats', methods=['GET'])
def get_stats():
    """获取系统统计信息"""
    try:
        stats = {
            'total_classifications': ClassificationResult.query.count(),
            'total_questions': QAHistory.query.count(),
            'total_images': ImageRecord.query.count(),
            'avg_classification_time': db.session.query(
                db.func.avg(ClassificationResult.inference_time)
            ).scalar() or 0,
            'avg_qa_response_time': db.session.query(
                db.func.avg(QAHistory.response_time)
            ).scalar() or 0
        }
        
        return jsonify({
            'success': True,
            'data': stats,
            'timestamp': datetime.utcnow().isoformat()
        }), 200
        
    except Exception as e:
        current_app.logger.error(f"Stats error: {e}")
        return jsonify({
            'success': False,
            'error': 'Unable to fetch statistics'
        }), 500