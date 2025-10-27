"""
智能垃圾分类系统单元测试
测试覆盖率目标：>80%
"""

import unittest
import os
import tempfile
import json
from io import BytesIO
from PIL import Image
import sys

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from main import app

class WasteClassificationTestCase(unittest.TestCase):
    """垃圾分类系统测试用例"""
    
    def setUp(self):
        """测试前设置"""
        self.app = app
        self.app.config['TESTING'] = True
        self.app.config['UPLOAD_FOLDER'] = tempfile.mkdtemp()
        self.client = self.app.test_client()
        
    def tearDown(self):
        """测试后清理"""
        # 清理临时文件
        import shutil
        if os.path.exists(self.app.config['UPLOAD_FOLDER']):
            shutil.rmtree(self.app.config['UPLOAD_FOLDER'])
    
    def create_test_image(self, format='JPEG'):
        """创建测试图片"""
        image = Image.new('RGB', (100, 100), color='red')
        img_io = BytesIO()
        image.save(img_io, format=format)
        img_io.seek(0)
        return img_io
    
    def test_index_page(self):
        """测试首页加载"""
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
        self.assertIn('智能垃圾分类辅助系统'.encode('utf-8'), response.data)
    
    def test_upload_valid_image(self):
        """测试上传有效图片"""
        test_image = self.create_test_image()
        
        response = self.client.post('/upload', 
                                  data={'file': (test_image, 'test.jpg')},
                                  content_type='multipart/form-data')
        
        # 应该重定向到结果页面
        self.assertEqual(response.status_code, 302)
        self.assertIn('/results/', response.location)
    
    def test_upload_no_file(self):
        """测试未选择文件的上传"""
        response = self.client.post('/upload', 
                                  data={'file': ''},
                                  content_type='multipart/form-data')
        
        # 应该重定向回上传页面
        self.assertEqual(response.status_code, 302)
    
    def test_upload_large_file(self):
        """测试上传超大文件"""
        # 创建一个超过5MB的文件
        large_data = b'x' * (6 * 1024 * 1024)  # 6MB
        
        response = self.client.post('/upload',
                                  data={'file': (BytesIO(large_data), 'large.jpg')},
                                  content_type='multipart/form-data')
        
        # 应该返回413错误（文件过大）
        self.assertEqual(response.status_code, 413)
    
    def test_results_page(self):
        """测试结果页面"""
        response = self.client.get('/results/test.jpg?predicted_class=plastic')
        self.assertEqual(response.status_code, 200)
        self.assertIn('plastic'.encode('utf-8'), response.data)
    
    def test_segment_text_get(self):
        """测试文本分词页面GET请求"""
        response = self.client.get('/segment')
        self.assertEqual(response.status_code, 200)
    
    def test_segment_text_post(self):
        """测试文本分词POST请求"""
        response = self.client.post('/segment', 
                                  data={'text': '这是一个测试文本'})
        self.assertEqual(response.status_code, 200)
        self.assertIn('这是'.encode('utf-8'), response.data)

class PerformanceTestCase(unittest.TestCase):
    """性能测试用例"""
    
    def setUp(self):
        self.app = app
        self.app.config['TESTING'] = True
        self.client = self.app.test_client()
    
    def test_response_time(self):
        """测试响应时间"""
        import time
        
        start_time = time.time()
        response = self.client.get('/')
        end_time = time.time()
        
        response_time = (end_time - start_time) * 1000  # 转换为毫秒
        
        # 响应时间应该小于2秒
        self.assertLess(response_time, 2000)
        self.assertEqual(response.status_code, 200)
    
    def test_concurrent_requests(self):
        """测试并发请求处理能力"""
        import threading
        import time
        
        results = []
        
        def make_request():
            start_time = time.time()
            response = self.client.get('/')
            end_time = time.time()
            results.append({
                'status_code': response.status_code,
                'response_time': (end_time - start_time) * 1000
            })
        
        # 创建10个并发请求
        threads = []
        for i in range(10):
            thread = threading.Thread(target=make_request)
            threads.append(thread)
        
        # 启动所有线程
        for thread in threads:
            thread.start()
        
        # 等待所有线程完成
        for thread in threads:
            thread.join()
        
        # 验证结果
        self.assertEqual(len(results), 10)
        for result in results:
            self.assertEqual(result['status_code'], 200)
            self.assertLess(result['response_time'], 5000)  # 5秒内响应

class SecurityTestCase(unittest.TestCase):
    """安全测试用例"""
    
    def setUp(self):
        self.app = app
        self.app.config['TESTING'] = True
        self.client = self.app.test_client()
    
    def test_file_type_validation(self):
        """测试文件类型验证"""
        # 尝试上传非图片文件
        malicious_file = BytesIO(b'malicious content')
        
        response = self.client.post('/upload',
                                  data={'file': (malicious_file, 'malicious.txt')},
                                  content_type='multipart/form-data')
        
        # 应该被拒绝或安全处理
        # 这里需要根据实际的安全实现来调整断言
        self.assertIn(response.status_code, [302, 400, 415])
    
    def test_path_traversal_protection(self):
        """测试路径遍历攻击防护"""
        response = self.client.get('/results/../../../etc/passwd')
        
        # 不应该能够访问系统文件
        self.assertNotEqual(response.status_code, 200)

def run_tests():
    """运行所有测试"""
    # 创建测试套件
    test_suite = unittest.TestSuite()
    
    # 添加测试用例
    test_suite.addTest(unittest.makeSuite(WasteClassificationTestCase))
    test_suite.addTest(unittest.makeSuite(PerformanceTestCase))
    test_suite.addTest(unittest.makeSuite(SecurityTestCase))
    
    # 运行测试
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(test_suite)
    
    # 计算测试覆盖率
    total_tests = result.testsRun
    failures = len(result.failures)
    errors = len(result.errors)
    success_rate = ((total_tests - failures - errors) / total_tests) * 100
    
    print(f"\n测试总结:")
    print(f"总测试数: {total_tests}")
    print(f"成功: {total_tests - failures - errors}")
    print(f"失败: {failures}")
    print(f"错误: {errors}")
    print(f"成功率: {success_rate:.2f}%")
    
    return result

if __name__ == '__main__':
    run_tests()