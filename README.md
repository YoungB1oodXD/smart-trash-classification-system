# 智能垃圾分类辅助系统

基于深度学习和大语言模型的智能垃圾分类系统，集成了图像识别、环保知识问答和性能监控功能。

## 🌟 主要功能

- **智能图像分类**: 使用YOLO模型识别垃圾类型（塑料、纸张、玻璃、金属、纸板、垃圾）
- **环保知识问答**: 集成DeepSeek+Ollama大语言模型，提供专业环保咨询
- **拖拽上传界面**: 现代化响应式Web界面，支持拖拽上传
- **实时性能监控**: 集成Prometheus+Grafana监控系统
- **代码质量保证**: 自动化测试和代码质量检查
- **容器化部署**: 完整的Docker部署方案

## 🏗️ 系统架构

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   前端界面      │    │   Flask应用     │    │   AI模型服务    │
│   (HTML/CSS/JS) │◄──►│   (Python)      │◄──►│   (YOLO/Ollama) │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                              │
                              ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   监控系统      │    │   数据存储      │    │   反向代理      │
│ (Prometheus)    │◄──►│   (SQLite)      │    │   (Nginx)       │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

## 🚀 快速开始

### 方式一：Docker部署（推荐）

1. **克隆项目**
```bash
git clone <repository-url>
cd Trae_store
```

2. **启动服务**
```bash
# 启动完整服务栈
docker-compose up -d

# 仅启动核心应用
docker-compose up -d waste-classifier
```

3. **访问应用**
- 主应用: http://localhost:5000
- 监控面板: http://localhost:3000 (Grafana, admin/admin123)
- 指标收集: http://localhost:9090 (Prometheus)

### 方式二：本地开发

1. **环境准备**
```bash
# 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 安装依赖
cd app
pip install -r requirements.txt
```

2. **安装Ollama（用于问答功能）**
```bash
# 下载并安装Ollama
curl -fsSL https://ollama.ai/install.sh | sh

# 拉取模型
ollama pull deepseek-r1:7b
```

3. **启动应用**
```bash
python main.py
```

## 📁 项目结构

```
Trae_store/
├── app/                    # 主应用目录
│   ├── api/               # API路由
│   ├── database/          # 数据库模型
│   ├── models/            # AI模型文件
│   ├── monitoring/        # 性能监控
│   ├── quality/           # 代码质量检查
│   ├── static/            # 静态资源
│   ├── templates/         # HTML模板
│   ├── tests/             # 单元测试
│   └── main.py           # 主程序入口
├── monitoring/            # 监控配置
├── docker-compose.yml     # Docker编排文件
├── Dockerfile            # Docker镜像配置
├── nginx.conf            # Nginx配置
└── README.md             # 项目说明
```

## 🔧 配置说明

### 环境变量

```bash
# Flask配置
FLASK_ENV=production
FLASK_APP=main.py

# 上传配置
MAX_CONTENT_LENGTH=5242880  # 5MB

# 数据库配置
DATABASE_URL=sqlite:///waste_classifier.db

# Ollama配置
OLLAMA_HOST=http://localhost:11434
OLLAMA_MODEL=deepseek-r1:7b
```

### Docker服务配置

- **waste-classifier**: 主应用服务 (端口5000)
- **ollama**: LLM服务 (端口11434)
- **redis**: 缓存服务 (端口6379)
- **nginx**: 反向代理 (端口80/443)
- **prometheus**: 监控收集 (端口9090)
- **grafana**: 监控面板 (端口3000)

## 🧪 测试和质量保证

### 运行测试
```bash
# 单元测试
python tests/test_app.py

# 使用pytest（需要安装）
pip install pytest
pytest tests/ -v
```

### 代码质量检查
```bash
# 运行质量检查
python quality/code_quality.py

# 查看报告
cat quality/reports/quality_report_*.json
```

### 性能监控
```bash
# 启动性能监控
python monitoring/performance_monitor.py

# 查看实时指标
curl http://localhost:5000/api/metrics
```

## 📊 监控和告警

系统集成了完整的监控解决方案：

### Prometheus指标
- 请求响应时间
- 错误率统计
- 系统资源使用
- 业务指标监控

### Grafana仪表板
- 应用性能概览
- 系统资源监控
- 用户行为分析
- 告警状态展示

### 告警规则
- 应用宕机告警
- 高响应时间告警
- 资源使用率告警
- 业务异常告警

## 🔒 安全特性

- **文件上传验证**: 严格的文件类型和大小限制
- **输入验证**: 防止XSS和注入攻击
- **访问控制**: Nginx反向代理和限流
- **安全头**: 完整的HTTP安全头配置
- **容器隔离**: Docker容器安全隔离

## 🚀 部署建议

### 生产环境部署

1. **使用HTTPS**
```bash
# 生成SSL证书
mkdir ssl
openssl req -x509 -nodes -days 365 -newkey rsa:2048 \
  -keyout ssl/key.pem -out ssl/cert.pem
```

2. **配置域名**
```bash
# 修改nginx.conf中的server_name
server_name your-domain.com;
```

3. **数据持久化**
```bash
# 确保重要数据目录挂载到宿主机
volumes:
  - ./data:/app/data
  - ./uploads:/app/uploads
```

### 性能优化

1. **启用缓存**
```bash
# Redis缓存配置
docker-compose up -d redis
```

2. **负载均衡**
```bash
# 多实例部署
docker-compose up -d --scale waste-classifier=3
```

3. **资源限制**
```yaml
# docker-compose.yml中添加资源限制
deploy:
  resources:
    limits:
      cpus: '1.0'
      memory: 1G
```

## 🤝 贡献指南

1. Fork项目
2. 创建功能分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 开启Pull Request

## 📝 更新日志

### v1.0.0 (2024-01-27)
- ✨ 初始版本发布
- 🎯 YOLO垃圾分类功能
- 🤖 DeepSeek问答集成
- 📱 响应式Web界面
- 🐳 Docker容器化部署
- 📊 Prometheus监控集成
- 🧪 完整测试覆盖

## 📄 许可证

本项目采用 MIT 许可证 - 查看 [LICENSE](LICENSE) 文件了解详情

## 🙏 致谢

- [YOLO](https://github.com/ultralytics/ultralytics) - 目标检测模型
- [Ollama](https://ollama.ai/) - 本地LLM运行环境
- [DeepSeek](https://deepseek.com/) - 大语言模型
- [Flask](https://flask.palletsprojects.com/) - Web框架
- [Prometheus](https://prometheus.io/) - 监控系统

## 📞 联系方式

如有问题或建议，请通过以下方式联系：

- 📧 Email: your-email@example.com
- 🐛 Issues: [GitHub Issues](https://github.com/your-repo/issues)
- 💬 讨论: [GitHub Discussions](https://github.com/your-repo/discussions)