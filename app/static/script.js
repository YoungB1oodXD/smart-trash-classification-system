// 智能垃圾分类辅助系统 - 前端交互脚本

class WasteClassificationApp {
    constructor() {
        this.currentFile = null;
        this.chatHistory = [];
        this.init();
    }

    init() {
        this.setupEventListeners();
        this.setupDragAndDrop();
        this.loadChatHistory();
    }

    setupEventListeners() {
        // 文件选择器事件
        const fileInput = document.getElementById('file-input');
        if (fileInput) {
            fileInput.addEventListener('change', (e) => this.handleFileSelect(e));
        }

        // 上传按钮事件
        const uploadBtn = document.getElementById('upload-btn');
        if (uploadBtn) {
            uploadBtn.addEventListener('click', () => this.triggerFileSelect());
        }

        // 分类按钮事件
        const classifyBtn = document.getElementById('classify-btn');
        if (classifyBtn) {
            classifyBtn.addEventListener('click', () => this.classifyImage());
        }

        // 重新选择按钮事件
        const resetBtn = document.getElementById('reset-btn');
        if (resetBtn) {
            resetBtn.addEventListener('click', () => this.resetUpload());
        }

        // 问答发送按钮事件
        const sendBtn = document.getElementById('send-btn');
        if (sendBtn) {
            sendBtn.addEventListener('click', () => this.sendQuestion());
        }

        // 问答输入框回车事件
        const questionInput = document.getElementById('question-input');
        if (questionInput) {
            questionInput.addEventListener('keypress', (e) => {
                if (e.key === 'Enter') {
                    this.sendQuestion();
                }
            });
        }
    }

    setupDragAndDrop() {
        const uploadArea = document.getElementById('upload-area');
        if (!uploadArea) return;

        // 防止默认拖拽行为
        ['dragenter', 'dragover', 'dragleave', 'drop'].forEach(eventName => {
            uploadArea.addEventListener(eventName, this.preventDefaults, false);
            document.body.addEventListener(eventName, this.preventDefaults, false);
        });

        // 拖拽高亮效果
        ['dragenter', 'dragover'].forEach(eventName => {
            uploadArea.addEventListener(eventName, () => this.highlight(uploadArea), false);
        });

        ['dragleave', 'drop'].forEach(eventName => {
            uploadArea.addEventListener(eventName, () => this.unhighlight(uploadArea), false);
        });

        // 处理文件拖放
        uploadArea.addEventListener('drop', (e) => this.handleDrop(e), false);
    }

    preventDefaults(e) {
        e.preventDefault();
        e.stopPropagation();
    }

    highlight(element) {
        element.classList.add('dragover');
    }

    unhighlight(element) {
        element.classList.remove('dragover');
    }

    handleDrop(e) {
        const dt = e.dataTransfer;
        const files = dt.files;
        
        if (files.length > 0) {
            this.handleFile(files[0]);
        }
    }

    triggerFileSelect() {
        const fileInput = document.getElementById('file-input');
        if (fileInput) {
            fileInput.click();
        }
    }

    handleFileSelect(e) {
        const file = e.target.files[0];
        if (file) {
            this.handleFile(file);
        }
    }

    handleFile(file) {
        // 验证文件类型
        if (!this.validateFile(file)) {
            return;
        }

        this.currentFile = file;
        this.showPreview(file);
    }

    validateFile(file) {
        const allowedTypes = ['image/jpeg', 'image/jpg', 'image/png'];
        const maxSize = 5 * 1024 * 1024; // 5MB

        if (!allowedTypes.includes(file.type)) {
            this.showError('请选择JPG或PNG格式的图片文件');
            return false;
        }

        if (file.size > maxSize) {
            this.showError('文件大小不能超过5MB');
            return false;
        }

        return true;
    }

    showPreview(file) {
        const reader = new FileReader();
        reader.onload = (e) => {
            const uploadArea = document.getElementById('upload-area');
            const previewArea = document.getElementById('preview-area');
            const previewImage = document.getElementById('preview-image');

            if (uploadArea && previewArea && previewImage) {
                uploadArea.style.display = 'none';
                previewArea.style.display = 'block';
                previewImage.src = e.target.result;
                previewImage.classList.add('fade-in');
            }
        };
        reader.readAsDataURL(file);
    }

    async classifyImage() {
        if (!this.currentFile) {
            this.showError('请先选择一张图片');
            return;
        }

        this.showLoading('正在分析图片，请稍候...');

        try {
            const formData = new FormData();
            formData.append('image', this.currentFile);

            const response = await fetch('/api/classify_trash', {
                method: 'POST',
                body: formData
            });

            const result = await response.json();
            this.hideLoading();

            if (result.success) {
                this.showClassificationResult(result.data);
            } else {
                this.showError(result.message || '分类失败，请重试');
            }
        } catch (error) {
            this.hideLoading();
            this.showError('网络错误，请检查连接后重试');
            console.error('Classification error:', error);
        }
    }

    showClassificationResult(data) {
        const resultArea = document.getElementById('result-area');
        if (!resultArea) return;

        const resultHTML = `
            <div class="result-card fade-in">
                <div class="result-header">
                    <h3><i class="fas fa-check-circle"></i> 分类结果</h3>
                </div>
                <div class="result-content">
                    <div class="result-item">
                        <span class="result-label">垃圾类型：</span>
                        <span class="result-value" style="color: ${data.color}">${data.category}</span>
                    </div>
                    <div class="result-item">
                        <span class="result-label">分类：</span>
                        <span class="result-value">${data.type}</span>
                    </div>
                    <div class="result-item">
                        <span class="result-label">置信度：</span>
                        <span class="result-value">${data.confidence}%</span>
                    </div>
                    <div class="result-item">
                        <span class="result-label">处理建议：</span>
                        <span class="result-value">${data.suggestion}</span>
                    </div>
                </div>
            </div>
        `;

        resultArea.innerHTML = resultHTML;
        resultArea.style.display = 'block';
    }

    resetUpload() {
        this.currentFile = null;
        
        const uploadArea = document.getElementById('upload-area');
        const previewArea = document.getElementById('preview-area');
        const resultArea = document.getElementById('result-area');
        const fileInput = document.getElementById('file-input');

        if (uploadArea) uploadArea.style.display = 'block';
        if (previewArea) previewArea.style.display = 'none';
        if (resultArea) resultArea.style.display = 'none';
        if (fileInput) fileInput.value = '';
    }

    async sendQuestion() {
        const questionInput = document.getElementById('question-input');
        if (!questionInput) return;

        const question = questionInput.value.trim();
        if (!question) {
            this.showError('请输入您的问题');
            return;
        }

        // 添加用户消息到聊天界面
        this.addMessage(question, 'user');
        questionInput.value = '';

        // 显示加载状态
        const loadingId = this.addLoadingMessage();

        try {
            const response = await fetch('/api/chat', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ question: question })
            });

            const result = await response.json();
            this.removeLoadingMessage(loadingId);

            if (result.success) {
                this.addMessage(result.data.answer, 'bot');
                this.chatHistory.push({
                    question: question,
                    answer: result.data.answer,
                    timestamp: new Date().toISOString()
                });
                this.saveChatHistory();
            } else {
                this.addMessage('抱歉，我无法回答这个问题。请稍后重试。', 'bot');
            }
        } catch (error) {
            this.removeLoadingMessage(loadingId);
            this.addMessage('网络连接出现问题，请检查网络后重试。', 'bot');
            console.error('Question error:', error);
        }
    }

    addMessage(content, type) {
        const chatMessages = document.getElementById('chat-messages');
        if (!chatMessages) return;

        const messageId = 'msg-' + Date.now();
        const messageHTML = `
            <div class="message ${type}-message fade-in" id="${messageId}">
                <div class="message-content">
                    <i class="fas ${type === 'user' ? 'fa-user' : 'fa-robot'}"></i>
                    <p>${content}</p>
                </div>
            </div>
        `;

        chatMessages.insertAdjacentHTML('beforeend', messageHTML);
        chatMessages.scrollTop = chatMessages.scrollHeight;
        
        return messageId;
    }

    addLoadingMessage() {
        const chatMessages = document.getElementById('chat-messages');
        if (!chatMessages) return;

        const loadingId = 'loading-' + Date.now();
        const loadingHTML = `
            <div class="message bot-message" id="${loadingId}">
                <div class="message-content">
                    <i class="fas fa-robot"></i>
                    <p>正在思考中...</p>
                </div>
            </div>
        `;

        chatMessages.insertAdjacentHTML('beforeend', loadingHTML);
        chatMessages.scrollTop = chatMessages.scrollHeight;
        
        return loadingId;
    }

    removeLoadingMessage(loadingId) {
        const loadingMessage = document.getElementById(loadingId);
        if (loadingMessage) {
            loadingMessage.remove();
        }
    }

    showLoading(message = '加载中...') {
        const loadingOverlay = document.getElementById('loading-overlay');
        if (loadingOverlay) {
            const messageElement = loadingOverlay.querySelector('p');
            if (messageElement) {
                messageElement.textContent = message;
            }
            loadingOverlay.style.display = 'flex';
        }
    }

    hideLoading() {
        const loadingOverlay = document.getElementById('loading-overlay');
        if (loadingOverlay) {
            loadingOverlay.style.display = 'none';
        }
    }

    showError(message) {
        // 简单的错误提示，可以后续改为更美观的模态框
        alert(message);
    }

    loadChatHistory() {
        try {
            const saved = localStorage.getItem('waste_classification_chat_history');
            if (saved) {
                this.chatHistory = JSON.parse(saved);
                // 可以选择性地恢复聊天记录到界面
                // this.restoreChatMessages();
            }
        } catch (error) {
            console.error('Failed to load chat history:', error);
        }
    }

    saveChatHistory() {
        try {
            localStorage.setItem('waste_classification_chat_history', JSON.stringify(this.chatHistory));
        } catch (error) {
            console.error('Failed to save chat history:', error);
        }
    }

    restoreChatMessages() {
        const chatMessages = document.getElementById('chat-messages');
        if (!chatMessages || this.chatHistory.length === 0) return;

        // 只恢复最近的几条消息，避免界面过于拥挤
        const recentHistory = this.chatHistory.slice(-5);
        
        recentHistory.forEach(item => {
            this.addMessage(item.question, 'user');
            this.addMessage(item.answer, 'bot');
        });
    }
}

// 页面加载完成后初始化应用
document.addEventListener('DOMContentLoaded', () => {
    new WasteClassificationApp();
});

// 工具函数
function formatFileSize(bytes) {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
}

function formatTimestamp(timestamp) {
    const date = new Date(timestamp);
    return date.toLocaleString('zh-CN', {
        year: 'numeric',
        month: '2-digit',
        day: '2-digit',
        hour: '2-digit',
        minute: '2-digit'
    });
}