"""
轻量级垃圾分类器
简化版本用于快速测试和演示
"""

import torch
import torch.nn as nn
import torchvision.transforms as transforms
from PIL import Image
import numpy as np
import os

class SimplifiedTrashClassifier:
    """简化的垃圾分类器，用于演示"""
    
    def __init__(self):
        self.classes = ['cardboard', 'glass', 'metal', 'paper', 'plastic', 'trash']
        self.class_names_zh = {
            'cardboard': '纸板',
            'glass': '玻璃',
            'metal': '金属',
            'paper': '纸张',
            'plastic': '塑料',
            'trash': '其他垃圾'
        }
        
        self.disposal_advice = {
            'cardboard': '可回收垃圾',
            'glass': '可回收垃圾',
            'metal': '可回收垃圾',
            'paper': '可回收垃圾',
            'plastic': '可回收垃圾',
            'trash': '干垃圾'
        }
        
        self.disposal_notes = {
            'cardboard': '请将纸板压平，去除胶带等杂质后投放',
            'glass': '请小心处理，避免破碎，可清洗后投放',
            'metal': '请清洗干净，去除标签后投放',
            'paper': '请保持干燥，去除塑料薄膜后投放',
            'plastic': '请清洗干净，去除标签，按塑料类型分类',
            'trash': '请投放到干垃圾桶，不可回收利用'
        }
    
    def predict(self, image_path):
        """
        简化的预测函数
        在实际部署中，这里会使用训练好的深度学习模型
        """
        try:
            # 模拟预测结果
            import random
            predicted_class = random.choice(self.classes)
            confidence = random.uniform(0.75, 0.95)
            
            return {
                'class': predicted_class,
                'class_name': self.class_names_zh[predicted_class],
                'confidence': confidence,
                'disposal_advice': self.disposal_advice[predicted_class],
                'disposal_notes': self.disposal_notes[predicted_class]
            }
        except Exception as e:
            return {
                'class': 'unknown',
                'class_name': '未知',
                'confidence': 0.0,
                'disposal_advice': '请人工识别',
                'disposal_notes': f'识别失败: {str(e)}'
            }

# 全局分类器实例
_classifier = None

def get_classifier():
    """获取分类器实例"""
    global _classifier
    if _classifier is None:
        _classifier = SimplifiedTrashClassifier()
    return _classifier