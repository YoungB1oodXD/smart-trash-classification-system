"""
智能垃圾分类系统性能监控模块
实时监控系统性能指标，包括响应时间、内存使用、CPU使用率等
"""

import time
import psutil
import threading
import json
import os
from datetime import datetime, timedelta
from collections import deque
import logging

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('monitoring/performance.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

class PerformanceMonitor:
    """性能监控器"""
    
    def __init__(self, max_records=1000):
        self.max_records = max_records
        self.metrics = {
            'response_times': deque(maxlen=max_records),
            'memory_usage': deque(maxlen=max_records),
            'cpu_usage': deque(maxlen=max_records),
            'request_count': deque(maxlen=max_records),
            'error_count': deque(maxlen=max_records)
        }
        self.start_time = time.time()
        self.request_count = 0
        self.error_count = 0
        self.is_monitoring = False
        self.monitor_thread = None
        
    def start_monitoring(self, interval=5):
        """开始监控"""
        if self.is_monitoring:
            return
            
        self.is_monitoring = True
        self.monitor_thread = threading.Thread(
            target=self._monitor_loop, 
            args=(interval,),
            daemon=True
        )
        self.monitor_thread.start()
        logger.info("性能监控已启动")
    
    def stop_monitoring(self):
        """停止监控"""
        self.is_monitoring = False
        if self.monitor_thread:
            self.monitor_thread.join()
        logger.info("性能监控已停止")
    
    def _monitor_loop(self, interval):
        """监控循环"""
        while self.is_monitoring:
            try:
                # 收集系统指标
                timestamp = datetime.now()
                
                # CPU使用率
                cpu_percent = psutil.cpu_percent(interval=1)
                self.metrics['cpu_usage'].append({
                    'timestamp': timestamp.isoformat(),
                    'value': cpu_percent
                })
                
                # 内存使用率
                memory = psutil.virtual_memory()
                self.metrics['memory_usage'].append({
                    'timestamp': timestamp.isoformat(),
                    'value': memory.percent,
                    'available': memory.available,
                    'total': memory.total
                })
                
                # 请求计数
                self.metrics['request_count'].append({
                    'timestamp': timestamp.isoformat(),
                    'value': self.request_count
                })
                
                # 错误计数
                self.metrics['error_count'].append({
                    'timestamp': timestamp.isoformat(),
                    'value': self.error_count
                })
                
                # 检查性能阈值
                self._check_performance_thresholds(cpu_percent, memory.percent)
                
                time.sleep(interval)
                
            except Exception as e:
                logger.error(f"监控过程中发生错误: {e}")
                time.sleep(interval)
    
    def _check_performance_thresholds(self, cpu_percent, memory_percent):
        """检查性能阈值并发出警告"""
        # CPU使用率警告阈值：80%
        if cpu_percent > 80:
            logger.warning(f"CPU使用率过高: {cpu_percent:.2f}%")
        
        # 内存使用率警告阈值：85%
        if memory_percent > 85:
            logger.warning(f"内存使用率过高: {memory_percent:.2f}%")
    
    def record_request(self, response_time, status_code):
        """记录请求指标"""
        timestamp = datetime.now()
        
        # 记录响应时间
        self.metrics['response_times'].append({
            'timestamp': timestamp.isoformat(),
            'value': response_time,
            'status_code': status_code
        })
        
        # 更新计数器
        self.request_count += 1
        if status_code >= 400:
            self.error_count += 1
    
    def get_current_metrics(self):
        """获取当前性能指标"""
        try:
            # 计算平均响应时间
            recent_responses = list(self.metrics['response_times'])[-100:]  # 最近100个请求
            avg_response_time = 0
            if recent_responses:
                avg_response_time = sum(r['value'] for r in recent_responses) / len(recent_responses)
            
            # 获取最新的系统指标
            latest_cpu = self.metrics['cpu_usage'][-1]['value'] if self.metrics['cpu_usage'] else 0
            latest_memory = self.metrics['memory_usage'][-1]['value'] if self.metrics['memory_usage'] else 0
            
            # 计算错误率
            error_rate = 0
            if self.request_count > 0:
                error_rate = (self.error_count / self.request_count) * 100
            
            # 计算运行时间
            uptime = time.time() - self.start_time
            
            return {
                'uptime': uptime,
                'total_requests': self.request_count,
                'total_errors': self.error_count,
                'error_rate': error_rate,
                'avg_response_time': avg_response_time,
                'current_cpu_usage': latest_cpu,
                'current_memory_usage': latest_memory,
                'timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"获取性能指标时发生错误: {e}")
            return {}
    
    def get_performance_report(self, hours=24):
        """生成性能报告"""
        try:
            cutoff_time = datetime.now() - timedelta(hours=hours)
            
            # 过滤指定时间范围内的数据
            filtered_responses = [
                r for r in self.metrics['response_times']
                if datetime.fromisoformat(r['timestamp']) > cutoff_time
            ]
            
            if not filtered_responses:
                return {"message": "指定时间范围内无数据"}
            
            # 计算统计信息
            response_times = [r['value'] for r in filtered_responses]
            
            report = {
                'time_range': f"最近{hours}小时",
                'total_requests': len(filtered_responses),
                'avg_response_time': sum(response_times) / len(response_times),
                'min_response_time': min(response_times),
                'max_response_time': max(response_times),
                'p95_response_time': self._calculate_percentile(response_times, 95),
                'p99_response_time': self._calculate_percentile(response_times, 99),
                'error_requests': len([r for r in filtered_responses if r['status_code'] >= 400]),
                'success_rate': len([r for r in filtered_responses if r['status_code'] < 400]) / len(filtered_responses) * 100
            }
            
            return report
            
        except Exception as e:
            logger.error(f"生成性能报告时发生错误: {e}")
            return {"error": str(e)}
    
    def _calculate_percentile(self, data, percentile):
        """计算百分位数"""
        if not data:
            return 0
        
        sorted_data = sorted(data)
        index = int((percentile / 100) * len(sorted_data))
        if index >= len(sorted_data):
            index = len(sorted_data) - 1
        
        return sorted_data[index]
    
    def export_metrics(self, filename=None):
        """导出性能指标到文件"""
        if not filename:
            filename = f"performance_metrics_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        try:
            export_data = {
                'export_time': datetime.now().isoformat(),
                'uptime': time.time() - self.start_time,
                'total_requests': self.request_count,
                'total_errors': self.error_count,
                'metrics': {
                    'response_times': list(self.metrics['response_times']),
                    'memory_usage': list(self.metrics['memory_usage']),
                    'cpu_usage': list(self.metrics['cpu_usage']),
                    'request_count': list(self.metrics['request_count']),
                    'error_count': list(self.metrics['error_count'])
                }
            }
            
            os.makedirs('monitoring/exports', exist_ok=True)
            filepath = f"monitoring/exports/{filename}"
            
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(export_data, f, indent=2, ensure_ascii=False)
            
            logger.info(f"性能指标已导出到: {filepath}")
            return filepath
            
        except Exception as e:
            logger.error(f"导出性能指标时发生错误: {e}")
            return None

# 全局性能监控器实例
performance_monitor = PerformanceMonitor()

def init_monitoring():
    """初始化性能监控"""
    os.makedirs('monitoring', exist_ok=True)
    performance_monitor.start_monitoring()

def get_monitor():
    """获取性能监控器实例"""
    return performance_monitor

# Flask中间件装饰器
def monitor_performance(f):
    """性能监控装饰器"""
    def decorated_function(*args, **kwargs):
        start_time = time.time()
        
        try:
            result = f(*args, **kwargs)
            status_code = getattr(result, 'status_code', 200)
        except Exception as e:
            status_code = 500
            logger.error(f"请求处理异常: {e}")
            raise
        finally:
            end_time = time.time()
            response_time = (end_time - start_time) * 1000  # 转换为毫秒
            performance_monitor.record_request(response_time, status_code)
        
        return result
    
    return decorated_function

if __name__ == "__main__":
    # 测试性能监控器
    monitor = PerformanceMonitor()
    monitor.start_monitoring(interval=2)
    
    # 模拟一些请求
    import random
    for i in range(10):
        response_time = random.uniform(50, 500)  # 50-500ms
        status_code = random.choice([200, 200, 200, 404, 500])  # 大部分成功请求
        monitor.record_request(response_time, status_code)
        time.sleep(1)
    
    # 获取当前指标
    metrics = monitor.get_current_metrics()
    print("当前性能指标:")
    print(json.dumps(metrics, indent=2, ensure_ascii=False))
    
    # 生成性能报告
    report = monitor.get_performance_report(hours=1)
    print("\n性能报告:")
    print(json.dumps(report, indent=2, ensure_ascii=False))
    
    # 导出指标
    export_file = monitor.export_metrics()
    print(f"\n指标已导出到: {export_file}")
    
    monitor.stop_monitoring()