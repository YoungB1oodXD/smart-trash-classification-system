from flask import Flask, request, render_template, redirect, url_for, flash, jsonify
from werkzeug.utils import secure_filename
import os
import cv2
from ultralytics import YOLO
import jieba
from datetime import datetime

# 暂时注释掉数据库相关导入，先让基本功能运行
# from flask_sqlalchemy import SQLAlchemy
# from api.routes import api_bp
# from database.models import db, init_db
# from models.lightweight_classifier import get_classifier

app = Flask(__name__, template_folder=os.path.join(os.path.dirname(os.path.abspath(__file__)), 'templates'), static_folder='static')

# 配置
UPLOAD_FOLDER = 'uploads'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 5 * 1024 * 1024  # 5MB max file size
app.secret_key = 'your-secret-key-here'  # 在生产环境中使用环境变量

# 暂时注释掉数据库配置
# app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///intelligent_waste_classifier.db'
# app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# 注册API蓝图
# app.register_blueprint(api_bp)

# 初始化数据库
# init_db(app)

# Load YOLO model (保持向后兼容)
model = YOLO('models/best.pt')

if not os.path.exists(app.config['UPLOAD_FOLDER']):
    os.makedirs(app.config['UPLOAD_FOLDER'])

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_file():
    """保持向后兼容的上传接口"""
    if 'file' not in request.files:
        return redirect(request.url)
    file = request.files['file']
    if file.filename == '':
        return redirect(request.url)
    if file:
        filename = file.filename
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)

        # 优先使用新的轻量级分类器
        # classifier = get_classifier()
        # result = classifier.predict(filepath)
        
        # 暂时使用YOLO模型进行分类
        results = model(filepath)
        class_id = int(results[0].boxes.cls[0])
        confidence = float(results[0].boxes.conf[0])
        
        # 简化的类别映射
        class_names = ['cardboard', 'glass', 'metal', 'paper', 'plastic', 'trash']
        predicted_class = class_names[class_id] if class_id < len(class_names) else 'unknown'

        return redirect(url_for('results', filename=filename, predicted_class=predicted_class))
    return redirect(request.url)

@app.route('/segment', methods=['GET', 'POST'])
def segment_text():
    if request.method == 'POST':
        text = request.form['text']
        seg_list = jieba.cut(text, cut_all=False)
        segmented_text = " ".join(seg_list)
        return render_template('segment_results.html', original_text=text, segmented_text=segmented_text)
    return render_template('segment_input.html')

@app.route('/results/<filename>')
def results(filename):
    predicted_class = request.args.get('predicted_class', 'Unknown')
    return render_template('results.html', filename=filename, predicted_class=predicted_class)

@app.route('/api/classify_trash', methods=['POST'])
def api_classify_trash():
    """新的API接口用于图片分类"""
    try:
        if 'image' not in request.files:
            return jsonify({'success': False, 'message': '没有上传图片文件'})
        
        file = request.files['image']
        if file.filename == '':
            return jsonify({'success': False, 'message': '没有选择文件'})
        
        # 保存文件
        filename = secure_filename(file.filename)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S_')
        filename = timestamp + filename
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        # 使用YOLO模型进行分类
        results = model(filepath)
        class_id = int(results[0].boxes.cls[0])
        confidence = float(results[0].boxes.conf[0])
        
        # 类别映射和建议
        class_mapping = {
            0: {'name': '纸板', 'type': '可回收垃圾', 'color': '#4CAF50', 'suggestion': '请将纸板压平后投入可回收垃圾桶'},
            1: {'name': '玻璃', 'type': '可回收垃圾', 'color': '#2196F3', 'suggestion': '请小心处理玻璃制品，投入可回收垃圾桶'},
            2: {'name': '金属', 'type': '可回收垃圾', 'color': '#FF9800', 'suggestion': '金属制品可以回收利用，请投入可回收垃圾桶'},
            3: {'name': '纸张', 'type': '可回收垃圾', 'color': '#4CAF50', 'suggestion': '纸张是重要的可回收资源，请投入可回收垃圾桶'},
            4: {'name': '塑料', 'type': '可回收垃圾', 'color': '#9C27B0', 'suggestion': '塑料制品请清洗干净后投入可回收垃圾桶'},
            5: {'name': '其他垃圾', 'type': '其他垃圾', 'color': '#757575', 'suggestion': '请投入其他垃圾桶'}
        }
        
        classification_info = class_mapping.get(class_id, class_mapping[5])
        
        return jsonify({
            'success': True,
            'data': {
                'category': classification_info['name'],
                'type': classification_info['type'],
                'confidence': round(confidence * 100, 2),
                'color': classification_info['color'],
                'suggestion': classification_info['suggestion'],
                'filename': filename
            }
        })
        
    except Exception as e:
        return jsonify({'success': False, 'message': f'分类失败: {str(e)}'})

@app.route('/api/chat', methods=['POST'])
def api_chat():
    """AI对话接口 - 使用Ollama本地DeepSeek R1模型"""
    try:
        import ollama
        
        data = request.get_json()
        question = data.get('question', '').strip()
        
        if not question:
            return jsonify({'success': False, 'message': '请输入问题'})
        
        # 构建环保相关的系统提示
        system_prompt = """你是一个专业的环保和垃圾分类助手。请根据用户的问题，提供准确、实用的环保知识和垃圾分类指导。
        
重点关注以下方面：
1. 垃圾分类的具体方法和标准
2. 环保生活方式的建议
3. 废物回收利用的知识
4. 环境保护的实用技巧

请用简洁明了的中文回答，避免过于冗长的解释。"""
        
        # 调用Ollama本地模型
        try:
            response = ollama.chat(
                model='deepseek-r1:7b',
                messages=[
                    {'role': 'system', 'content': system_prompt},
                    {'role': 'user', 'content': question}
                ],
                options={
                    'temperature': 0.7,
                    'top_p': 0.9,
                    'max_tokens': 500
                }
            )
            
            answer = response['message']['content'].strip()
            
        except Exception as ollama_error:
            print(f"Ollama调用失败: {ollama_error}")
            # 如果Ollama调用失败，回退到预设回答
            responses = {
                '垃圾分类': '垃圾分类是指按照垃圾的不同成分、属性、利用价值以及对环境的影响，并根据不同的处置方式，分成属性不同的若干种类。',
                '可回收垃圾': '可回收垃圾包括纸类、塑料、玻璃、金属和布料五大类。这些垃圾可以通过综合处理回收利用，减少污染，节约资源。',
                '有害垃圾': '有害垃圾是指对人体健康或者自然环境造成直接或者潜在危害的生活废弃物，包括废电池、废灯管、废药品、废油漆等。',
                '湿垃圾': '湿垃圾又称厨余垃圾，是指易腐烂的生物质废弃物，包括食材废料、剩菜剩饭、过期食品、瓜皮果核等。',
                '干垃圾': '干垃圾即其他垃圾，是指除可回收物、有害垃圾、湿垃圾以外的其他生活废弃物。'
            }
            
            answer = '很抱歉，AI服务暂时不可用。请尝试询问关于垃圾分类、可回收垃圾、有害垃圾、湿垃圾或干垃圾的问题。'
            for keyword, response in responses.items():
                if keyword in question:
                    answer = response
                    break
        
        return jsonify({
            'success': True,
            'data': {
                'question': question,
                'answer': answer,
                'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            }
        })
        
    except Exception as e:
        return jsonify({'success': False, 'message': f'对话失败: {str(e)}'})

if __name__ == '__main__':
    app.run(debug=True)