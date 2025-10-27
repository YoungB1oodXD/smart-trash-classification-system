# 中文分词功能分析与总结

## 1. 引言

本项目在原有的图像目标检测应用基础上，新增了中文分词功能。通过集成 `jieba` 库，用户现在可以输入中文文本，并获取分词结果。这扩展了应用的功能，使其不仅能处理图像数据，也能处理文本数据。

## 2. 实现细节

中文分词功能的实现主要涉及以下几个方面：

### 2.1 依赖管理

首先，在 `app/requirements.txt` 中添加了 `jieba` 库的依赖，确保项目环境能够正确安装和使用 `jieba`。

```
# app/requirements.txt
Flask
opencv-python
ultralytics
requests
jieba
```

### 2.2 后端逻辑 (`app/main.py`)

在 `app/main.py` 中，我们导入了 `jieba` 库，并新增了一个 `/segment` 路由来处理中文分词请求。

**导入 `jieba`:**

```python
# app/main.py
# ... existing code ...
import os
from ultralytics import YOLO
import jieba # 新增导入

app = Flask(__name__, template_folder=os.path.join(os.path.dirname(os.path.abspath(__file__)), 'templates'), static_folder='static')
# ... existing code ...
```

**`/segment` 路由:**

该路由支持 `GET` 和 `POST` 请求。
- 当接收到 `GET` 请求时，它会渲染 `segment_input.html` 页面，提供文本输入界面。
- 当接收到 `POST` 请求时，它会从表单中获取用户输入的文本，使用 `jieba.cut(text, cut_all=False)` 进行精确模式分词，然后将分词结果拼接成字符串，并渲染 `segment_results.html` 页面来显示结果。

```python
# app/main.py
# ... existing code ...

@app.route('/segment', methods=['GET', 'POST'])
def segment_text():
    if request.method == 'POST':
        text = request.form['text']
        seg_list = jieba.cut(text, cut_all=False) # 使用jieba进行分词
        segmented_text = " ".join(seg_list) # 将分词结果用空格连接
        return render_template('segment_results.html', original_text=text, segmented_text=segmented_text)
    return render_template('segment_input.html')

# ... existing code ...
```

### 2.3 前端界面

#### 2.3.1 输入页面 (`app/templates/segment_input.html`)

创建了一个新的 HTML 模板 `segment_input.html`，用于提供一个文本区域供用户输入待分词的中文文本，并包含一个提交按钮。

```html
<!-- app/templates/segment_input.html -->
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>中文分词</title>
    <link rel="stylesheet" href="{{ url_for('static', filename='style.css') }}">
</head>
<body>
    <div class="container">
        <h1>中文分词</h1>
        <form action="/segment" method="post">
            <textarea name="text" rows="10" cols="50" placeholder="请输入要分词的中文文本..."></textarea><br>
            <input type="submit" value="分词">
        </form>
        <p><a href="/">返回主页</a></p>
    </div>
</body>
</html>
```

#### 2.3.2 结果显示页面 (`app/templates/segment_results.html`)

创建了另一个新的 HTML 模板 `segment_results.html`，用于接收并显示原始文本和分词后的结果。

```html
<!-- app/templates/segment_results.html -->
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>分词结果</title>
    <link rel="stylesheet" href="{{ url_for('static', filename='style.css') }}">
</head>
<body>
    <div class="container">
        <h1>分词结果</h1>
        <h2>原始文本:</h2>
        <p>{{ original_text }}</p>
        <h2>分词结果:</h2>
        <p>{{ segmented_text }}</p>
        <p><a href="/segment">返回分词页面</a></p>
        <p><a href="/">返回主页</a></p>
    </div>
</body>
</html>
```

#### 2.3.3 主页链接 (`app/templates/index.html`)

在主页 `index.html` 中添加了一个链接，方便用户导航到中文分词功能页面。

```html
<!-- app/templates/index.html -->
<!-- ... existing code ... -->
        <form action="/upload" method="post" enctype="multipart/form-data">
            <label for="file-upload" class="custom-file-upload">
                选择文件
            </label>
            <input id="file-upload" type="file" name="file" accept="image/*" required>
            <button type="submit">Upload</button>
        </form>
        <p><a href="/segment">前往中文分词</a></p> <!-- 新增链接 -->
    </div>
</body>
</html>
```

## 3. 使用说明

1.  **启动应用:** 确保在正确的虚拟环境中运行 `python app/main.py`。
2.  **访问主页:** 在浏览器中打开 `http://127.0.0.1:5000`。
3.  **进入分词页面:** 点击主页上的“前往中文分词”链接。
4.  **输入文本:** 在文本框中输入您想要分词的中文文本。
5.  **查看结果:** 点击“分词”按钮，即可在结果页面看到原始文本和分词后的结果。

## 4. 总结

通过引入 `jieba` 库并设计相应的 Flask 路由和前端模板，我们成功地为应用添加了中文分词功能。这展示了如何将文本处理能力集成到现有的 Web 应用中，为用户提供了更丰富的交互体验。`jieba` 库的精确分词模式能够有效地将中文句子切分成有意义的词语，为后续的文本分析任务奠定了基础。