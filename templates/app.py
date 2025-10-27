from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
import pymysql
import bcrypt
import os
from dotenv import load_dotenv
import re

# 加载环境变量
load_dotenv()

app = Flask(__name__)
CORS(app)  # 启用CORS支持跨域请求

# 数据库连接配置
def get_db_connection():
    return pymysql.connect(
        host=os.getenv('DB_HOST', 'localhost'),
        user=os.getenv('DB_USER', 'root'),
        password=os.getenv('DB_PASSWORD', '123456'),
        db=os.getenv('DB_NAME', 'user_management'),
        charset='utf8mb4',
        cursorclass=pymysql.cursors.DictCursor
    )

# 邮箱验证函数
def is_valid_email(email):
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9-]+(?:\.[a-zA-Z0-9-]+)*\.[a-zA-Z]{2,6}$'
    return re.match(pattern, email) is not None

# 前端页面路由
@app.route('/')
def index():
    return render_template('login.html')

@app.route('/register')
def register_page():
    return render_template('register.html')

@app.route('/users')
def users_page():
    return render_template('users.html')

# API路由
@app.route('/api/register', methods=['POST'])
def register():
    data = request.json
    username = data.get('username')
    password = data.get('password')
    email = data.get('email')
    
    # 验证输入
    if not username or not password or not email:
        return jsonify({'success': False, 'message': '所有字段都是必填的'}), 400
    
    if not is_valid_email(email):
        return jsonify({'success': False, 'message': '无效的邮箱格式'}), 400
    
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # 检查用户名是否已存在
        cursor.execute("SELECT * FROM users WHERE username = %s", (username,))
        if cursor.fetchone():
            return jsonify({'success': False, 'message': '用户名已存在'}), 400
        
        # 检查邮箱是否已存在
        cursor.execute("SELECT * FROM users WHERE email = %s", (email,))
        if cursor.fetchone():
            return jsonify({'success': False, 'message': '邮箱已被注册'}), 400
        
        # 密码加密
        hashed_password = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
        
        # 插入新用户
        cursor.execute(
            "INSERT INTO users (username, password, email) VALUES (%s, %s, %s)",
            (username, hashed_password, email)
        )
        conn.commit()
        
        return jsonify({'success': True, 'message': '注册成功'}), 201
    
    except Exception as e:
        return jsonify({'success': False, 'message': f'注册失败: {str(e)}'}), 500
    
    finally:
        if 'conn' in locals():
            conn.close()

@app.route('/api/login', methods=['POST'])
def login():
    data = request.json
    username = data.get('username')
    password = data.get('password')
    
    # 验证输入
    if not username or not password:
        return jsonify({'success': False, 'message': '用户名和密码都是必填的'}), 400
    
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # 查询用户
        cursor.execute("SELECT * FROM users WHERE username = %s OR email = %s", (username, username))
        user = cursor.fetchone()
        
        if not user:
            return jsonify({'success': False, 'message': '用户不存在'}), 404
        
        # 验证密码
        if bcrypt.checkpw(password.encode('utf-8'), user['password'].encode('utf-8')):
            # 不返回密码
            user.pop('password', None)
            return jsonify({'success': True, 'message': '登录成功', 'user': user}), 200
        else:
            return jsonify({'success': False, 'message': '密码错误'}), 401
    
    except Exception as e:
        return jsonify({'success': False, 'message': f'登录失败: {str(e)}'}), 500
    
    finally:
        if 'conn' in locals():
            conn.close()

@app.route('/api/users', methods=['GET'])
def get_users():
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute("SELECT id, username, email, created_at FROM users")
        users = cursor.fetchall()
        
        return jsonify({'success': True, 'users': users}), 200
    
    except Exception as e:
        return jsonify({'success': False, 'message': f'获取用户列表失败: {str(e)}'}), 500
    
    finally:
        if 'conn' in locals():
            conn.close()

if __name__ == '__main__':
    app.run(debug=True)