"""
智能垃圾分类系统代码质量检查模块
实现代码规范检查、复杂度分析、安全扫描等质量保证措施
"""

import ast
import os
import re
import json
import subprocess
from datetime import datetime
from typing import List, Dict, Any
import logging

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class CodeQualityChecker:
    """代码质量检查器"""
    
    def __init__(self, project_root="."):
        self.project_root = project_root
        self.issues = []
        self.metrics = {}
        
    def check_all(self):
        """执行所有质量检查"""
        logger.info("开始代码质量检查...")
        
        # 获取所有Python文件
        python_files = self._get_python_files()
        
        for file_path in python_files:
            logger.info(f"检查文件: {file_path}")
            
            # 读取文件内容
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                # 执行各项检查
                self._check_code_style(file_path, content)
                self._check_complexity(file_path, content)
                self._check_security(file_path, content)
                self._check_documentation(file_path, content)
                self._check_imports(file_path, content)
                
            except Exception as e:
                logger.error(f"检查文件 {file_path} 时发生错误: {e}")
        
        # 生成总体指标
        self._calculate_metrics()
        
        logger.info("代码质量检查完成")
        return self.get_report()
    
    def _get_python_files(self):
        """获取所有Python文件"""
        python_files = []
        
        for root, dirs, files in os.walk(self.project_root):
            # 跳过虚拟环境和缓存目录
            dirs[:] = [d for d in dirs if d not in ['.git', '__pycache__', '.pytest_cache', 'venv', 'env']]
            
            for file in files:
                if file.endswith('.py'):
                    python_files.append(os.path.join(root, file))
        
        return python_files
    
    def _check_code_style(self, file_path, content):
        """检查代码风格"""
        lines = content.split('\n')
        
        for i, line in enumerate(lines, 1):
            # 检查行长度（PEP 8建议最大79字符）
            if len(line) > 120:  # 稍微宽松一些
                self.issues.append({
                    'type': 'style',
                    'severity': 'warning',
                    'file': file_path,
                    'line': i,
                    'message': f'行长度超过120字符 ({len(line)}字符)',
                    'rule': 'line-length'
                })
            
            # 检查尾随空格
            if line.endswith(' ') or line.endswith('\t'):
                self.issues.append({
                    'type': 'style',
                    'severity': 'info',
                    'file': file_path,
                    'line': i,
                    'message': '行末有多余空格',
                    'rule': 'trailing-whitespace'
                })
            
            # 检查制表符使用
            if '\t' in line:
                self.issues.append({
                    'type': 'style',
                    'severity': 'warning',
                    'file': file_path,
                    'line': i,
                    'message': '使用制表符而非空格缩进',
                    'rule': 'indentation'
                })
    
    def _check_complexity(self, file_path, content):
        """检查代码复杂度"""
        try:
            tree = ast.parse(content)
            
            for node in ast.walk(tree):
                if isinstance(node, ast.FunctionDef):
                    complexity = self._calculate_cyclomatic_complexity(node)
                    
                    if complexity > 10:  # 复杂度阈值
                        self.issues.append({
                            'type': 'complexity',
                            'severity': 'warning',
                            'file': file_path,
                            'line': node.lineno,
                            'message': f'函数 {node.name} 复杂度过高 (复杂度: {complexity})',
                            'rule': 'cyclomatic-complexity'
                        })
                
                elif isinstance(node, ast.ClassDef):
                    # 检查类的方法数量
                    methods = [n for n in node.body if isinstance(n, ast.FunctionDef)]
                    if len(methods) > 20:
                        self.issues.append({
                            'type': 'complexity',
                            'severity': 'info',
                            'file': file_path,
                            'line': node.lineno,
                            'message': f'类 {node.name} 方法过多 ({len(methods)}个方法)',
                            'rule': 'class-complexity'
                        })
        
        except SyntaxError as e:
            self.issues.append({
                'type': 'syntax',
                'severity': 'error',
                'file': file_path,
                'line': e.lineno or 0,
                'message': f'语法错误: {e.msg}',
                'rule': 'syntax-error'
            })
    
    def _calculate_cyclomatic_complexity(self, node):
        """计算圈复杂度"""
        complexity = 1  # 基础复杂度
        
        for child in ast.walk(node):
            # 条件语句增加复杂度
            if isinstance(child, (ast.If, ast.While, ast.For, ast.AsyncFor)):
                complexity += 1
            # 异常处理增加复杂度
            elif isinstance(child, ast.ExceptHandler):
                complexity += 1
            # 逻辑运算符增加复杂度
            elif isinstance(child, ast.BoolOp):
                complexity += len(child.values) - 1
        
        return complexity
    
    def _check_security(self, file_path, content):
        """检查安全问题"""
        lines = content.split('\n')
        
        # 安全模式检查
        security_patterns = [
            (r'eval\s*\(', 'eval函数使用存在安全风险'),
            (r'exec\s*\(', 'exec函数使用存在安全风险'),
            (r'os\.system\s*\(', 'os.system使用存在命令注入风险'),
            (r'subprocess\.call.*shell=True', 'subprocess使用shell=True存在安全风险'),
            (r'pickle\.loads?\s*\(', 'pickle反序列化存在安全风险'),
            (r'password\s*=\s*["\'][^"\']+["\']', '硬编码密码存在安全风险'),
            (r'secret\s*=\s*["\'][^"\']+["\']', '硬编码密钥存在安全风险'),
        ]
        
        for i, line in enumerate(lines, 1):
            for pattern, message in security_patterns:
                if re.search(pattern, line, re.IGNORECASE):
                    self.issues.append({
                        'type': 'security',
                        'severity': 'error',
                        'file': file_path,
                        'line': i,
                        'message': message,
                        'rule': 'security-risk'
                    })
    
    def _check_documentation(self, file_path, content):
        """检查文档字符串"""
        try:
            tree = ast.parse(content)
            
            for node in ast.walk(tree):
                if isinstance(node, (ast.FunctionDef, ast.ClassDef)):
                    # 检查是否有文档字符串
                    has_docstring = (
                        node.body and
                        isinstance(node.body[0], ast.Expr) and
                        isinstance(node.body[0].value, ast.Str)
                    )
                    
                    if not has_docstring:
                        node_type = "函数" if isinstance(node, ast.FunctionDef) else "类"
                        self.issues.append({
                            'type': 'documentation',
                            'severity': 'info',
                            'file': file_path,
                            'line': node.lineno,
                            'message': f'{node_type} {node.name} 缺少文档字符串',
                            'rule': 'missing-docstring'
                        })
        
        except SyntaxError:
            pass  # 语法错误已在复杂度检查中处理
    
    def _check_imports(self, file_path, content):
        """检查导入语句"""
        try:
            tree = ast.parse(content)
            
            imports = []
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        imports.append((alias.name, node.lineno))
                elif isinstance(node, ast.ImportFrom):
                    module = node.module or ''
                    for alias in node.names:
                        imports.append((f"{module}.{alias.name}", node.lineno))
            
            # 检查未使用的导入
            for import_name, line_no in imports:
                # 简单检查：在代码中搜索导入的模块名
                module_name = import_name.split('.')[0]
                if module_name not in content.replace(f"import {import_name}", ""):
                    self.issues.append({
                        'type': 'imports',
                        'severity': 'info',
                        'file': file_path,
                        'line': line_no,
                        'message': f'可能未使用的导入: {import_name}',
                        'rule': 'unused-import'
                    })
        
        except SyntaxError:
            pass
    
    def _calculate_metrics(self):
        """计算总体指标"""
        total_issues = len(self.issues)
        
        # 按严重程度分类
        severity_counts = {}
        for issue in self.issues:
            severity = issue['severity']
            severity_counts[severity] = severity_counts.get(severity, 0) + 1
        
        # 按类型分类
        type_counts = {}
        for issue in self.issues:
            issue_type = issue['type']
            type_counts[issue_type] = type_counts.get(issue_type, 0) + 1
        
        # 按文件分类
        file_counts = {}
        for issue in self.issues:
            file_path = issue['file']
            file_counts[file_path] = file_counts.get(file_path, 0) + 1
        
        self.metrics = {
            'total_issues': total_issues,
            'severity_distribution': severity_counts,
            'type_distribution': type_counts,
            'file_distribution': file_counts,
            'quality_score': max(0, 100 - total_issues * 2)  # 简单的质量评分
        }
    
    def get_report(self):
        """获取质量检查报告"""
        return {
            'timestamp': datetime.now().isoformat(),
            'metrics': self.metrics,
            'issues': self.issues,
            'summary': {
                'total_files_checked': len(set(issue['file'] for issue in self.issues)),
                'total_issues': len(self.issues),
                'critical_issues': len([i for i in self.issues if i['severity'] == 'error']),
                'quality_score': self.metrics.get('quality_score', 0)
            }
        }
    
    def export_report(self, filename=None):
        """导出质量检查报告"""
        if not filename:
            filename = f"quality_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        try:
            os.makedirs('quality/reports', exist_ok=True)
            filepath = f"quality/reports/{filename}"
            
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(self.get_report(), f, indent=2, ensure_ascii=False)
            
            logger.info(f"质量检查报告已导出到: {filepath}")
            return filepath
            
        except Exception as e:
            logger.error(f"导出质量检查报告时发生错误: {e}")
            return None

def run_quality_check(project_root="."):
    """运行代码质量检查"""
    checker = CodeQualityChecker(project_root)
    report = checker.check_all()
    
    # 打印摘要
    summary = report['summary']
    print(f"\n代码质量检查摘要:")
    print(f"检查文件数: {summary['total_files_checked']}")
    print(f"发现问题数: {summary['total_issues']}")
    print(f"严重问题数: {summary['critical_issues']}")
    print(f"质量评分: {summary['quality_score']}/100")
    
    # 导出报告
    report_file = checker.export_report()
    if report_file:
        print(f"详细报告已保存到: {report_file}")
    
    return report

if __name__ == "__main__":
    # 运行质量检查
    report = run_quality_check(".")
    
    # 显示前10个问题
    issues = report['issues'][:10]
    if issues:
        print("\n前10个问题:")
        for i, issue in enumerate(issues, 1):
            print(f"{i}. [{issue['severity'].upper()}] {issue['file']}:{issue['line']} - {issue['message']}")