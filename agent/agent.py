#!/usr/bin/env python3
"""
终端安全监控Agent主程序
负责采集终端信息、进行安全基线检查，并上报到后台服务器
"""
import sys
import os
import json
import time
import signal
import logging
import socket
import platform
import uuid
from datetime import datetime
from threading import Thread, Event

# 添加当前目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from collectors import ProcessCollector, PortCollector, PackageCollector
from network_monitor import NetworkMonitor
from storage import SQLiteStorage
from reporter import HTTPReporter
from security import BaselineChecker


class TerminalAgent:
    """终端安全监控Agent"""

    def __init__(self, config_path='config/agent_config.json'):
        """
        初始化Agent
        
        Args:
            config_path: 配置文件路径
        """
        self.config = self._load_config(config_path)
        self._setup_logging()
        
        self.agent_id = self.config.get('agent_id', f"agent-{uuid.uuid4().hex[:8]}")
        self.server_url = self.config.get('server_url', 'http://localhost:8080')
        
        # 初始化各模块
        self.process_collector = ProcessCollector()
        self.port_collector = PortCollector()
        self.package_collector = PackageCollector()
        self.network_monitor = NetworkMonitor()
        
        # 数据存储
        if self.config.get('enable_data_storage', True):
            self.storage = SQLiteStorage(self.config.get('storage_path', 'agent_data.db'))
        else:
            self.storage = None
        
        # HTTP上报
        self.reporter = HTTPReporter(
            self.server_url,
            self.agent_id,
            self.config.get('timeout', 30)
        )
        
        # 安全基线检查器
        self.baseline_checker = BaselineChecker()
        
        # 控制标志
        self.running = False
        self.stop_event = Event()
        
        # 注册信号处理
        signal.signal(signal.SIGINT, self._signal_handler)
        signal.signal(signal.SIGTERM, self._signal_handler)

    def _load_config(self, config_path: str) -> dict:
        """加载配置文件"""
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            print(f"加载配置文件失败: {e}, 使用默认配置")
            return {}

    def _setup_logging(self):
        """设置日志"""
        log_level = self.config.get('log_level', 'INFO')
        logging.basicConfig(
            level=getattr(logging, log_level),
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('agent.log'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)

    def _signal_handler(self, signum, frame):
        """信号处理函数"""
        self.logger.info(f"收到信号 {signum}, 正在停止Agent...")
        self.stop()

    def get_terminal_info(self) -> dict:
        """获取终端信息"""
        try:
            hostname = socket.gethostname()
            
            # 获取本机IP
            ip_address = '127.0.0.1'
            try:
                s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
                s.connect(('8.8.8.8', 80))
                ip_address = s.getsockname()[0]
                s.close()
            except:
                pass
            
            # 获取MAC地址
            mac_address = ':'.join(['{:02x}'.format((uuid.getnode() >> elements) & 0xff) 
                                   for elements in range(0,2*6,2)][::-1])
            
            return {
                'hostname': hostname,
                'ip_address': ip_address,
                'mac_address': mac_address,
                'os_type': platform.system(),
                'os_version': platform.version(),
                'os_release': platform.release(),
                'architecture': platform.machine(),
                'agent_id': self.agent_id,
                'start_time': datetime.now().isoformat()
            }
        except Exception as e:
            self.logger.error(f"获取终端信息失败: {e}")
            return {}

    def collect_data(self) -> dict:
        """采集数据"""
        self.logger.info("开始采集数据...")
        
        data = {
            'collect_time': datetime.now().isoformat()
        }
        
        # 采集进程信息
        try:
            processes = self.process_collector.collect()
            data['processes'] = processes
            
            # 检查可疑进程
            suspicious_processes = self.process_collector.check_suspicious_processes()
            if suspicious_processes:
                data['suspicious_processes'] = suspicious_processes
                self.logger.warning(f"发现{len(suspicious_processes)}个可疑进程")
        except Exception as e:
            self.logger.error(f"采集进程信息失败: {e}")
        
        # 采集端口信息
        try:
            ports = self.port_collector.collect()
            data['ports'] = ports
            
            # 检查可疑端口
            suspicious_ports = self.port_collector.check_suspicious_ports()
            if suspicious_ports:
                data['suspicious_ports'] = suspicious_ports
                self.logger.warning(f"发现{len(suspicious_ports)}个可疑端口")
        except Exception as e:
            self.logger.error(f"采集端口信息失败: {e}")
        
        # 采集安装程序信息
        try:
            packages = self.package_collector.collect()
            data['packages'] = packages
            
            # 检查漏洞软件包
            vulnerable_packages = self.package_collector.check_vulnerable_packages()
            if vulnerable_packages:
                data['vulnerable_packages'] = vulnerable_packages
                self.logger.warning(f"发现{len(vulnerable_packages)}个存在漏洞的软件包")
        except Exception as e:
            self.logger.error(f"采集安装程序信息失败: {e}")
        
        # 采集网络数据
        if self.config.get('enable_network_monitor', True):
            try:
                # 获取网络拓扑
                network_topology = self.network_monitor.get_network_topology()
                data['network_topology'] = network_topology
                
                # 获取流量统计
                traffic_stats = self.network_monitor.get_traffic_statistics()
                data['traffic_stats'] = traffic_stats
                
                # 检测网络异常
                anomalies = self.network_monitor.detect_anomalies()
                if anomalies:
                    data['network_anomalies'] = anomalies
                    self.logger.warning(f"发现{len(anomalies)}个网络异常")
            except Exception as e:
                self.logger.error(f"采集网络数据失败: {e}")
        
        self.logger.info("数据采集完成")
        return data

    def run_security_check(self, processes: list, ports: list, packages: list) -> list:
        """运行安全基线检查"""
        if not self.config.get('enable_security_check', True):
            return []
        
        self.logger.info("开始安全基线检查...")
        
        try:
            results = self.baseline_checker.check_all(processes, ports, packages)
            
            # 统计结果
            failed = [r for r in results if r['result'] == 'fail']
            warnings = [r for r in results if r['result'] == 'warning']
            
            self.logger.info(f"安全基线检查完成: {len(failed)}个失败, {len(warnings)}个警告")
            
            return results
        except Exception as e:
            self.logger.error(f"安全基线检查失败: {e}")
            return []

    def save_data(self, data: dict):
        """保存数据到本地数据库"""
        if not self.storage:
            return
        
        try:
            # 保存终端信息
            terminal_info = self.get_terminal_info()
            self.storage.save_terminal_info(self.agent_id, terminal_info)
            
            # 保存进程数据
            if 'processes' in data:
                self.storage.save_processes(self.agent_id, data['processes'])
            
            # 保存端口数据
            if 'ports' in data:
                self.storage.save_ports(self.agent_id, data['ports'])
            
            # 保存网络拓扑
            if 'network_topology' in data:
                self.storage.save_network_topology(self.agent_id, data['network_topology'])
            
            # 保存流量统计
            if 'traffic_stats' in data:
                self.storage.save_traffic_stats(self.agent_id, data['traffic_stats'])
            
            # 保存安装程序
            if 'packages' in data:
                self.storage.save_packages(self.agent_id, data['packages'])
            
            self.logger.info("数据保存成功")
        except Exception as e:
            self.logger.error(f"数据保存失败: {e}")

    def report_data(self, data: dict, baseline_results: list):
        """上报数据到服务器"""
        # 准备上报数据
        report_data = {
            'terminal_info': self.get_terminal_info(),
            'collect_time': data.get('collect_time'),
            'processes': data.get('processes', []),
            'ports': data.get('ports', []),
            'packages': data.get('packages', []),
            'network_topology': data.get('network_topology'),
            'traffic_stats': data.get('traffic_stats'),
            'security_baseline': baseline_results
        }
        
        # 添加告警信息
        alerts = []
        
        if 'suspicious_processes' in data:
            for proc in data['suspicious_processes']:
                alerts.append({
                    'alert_type': 'suspicious_process',
                    'severity': 'high',
                    'title': '发现可疑进程',
                    'description': proc.get('reason'),
                    'details': proc
                })
        
        if 'suspicious_ports' in data:
            for port in data['suspicious_ports']:
                alerts.append({
                    'alert_type': 'suspicious_port',
                    'severity': 'high',
                    'title': '发现可疑端口',
                    'description': port.get('reason'),
                    'details': port
                })
        
        if 'network_anomalies' in data:
            for anomaly in data['network_anomalies']:
                alerts.append({
                    'alert_type': 'network_anomaly',
                    'severity': anomaly.get('severity', 'medium'),
                    'title': '网络异常',
                    'description': anomaly.get('description'),
                    'details': anomaly
                })
        
        report_data['alerts'] = alerts
        
        # 上报数据
        max_retries = self.config.get('max_retries', 3)
        retry_delay = self.config.get('retry_delay', 5)
        
        for i in range(max_retries):
            if self.reporter.report_data(report_data):
                self.logger.info("数据上报成功")
                return True
            else:
                if i < max_retries - 1:
                    self.logger.warning(f"数据上报失败, {retry_delay}秒后重试...")
                    time.sleep(retry_delay)
        
        self.logger.error(f"数据上报失败，已达最大重试次数({max_retries})")
        return False

    def heartbeat(self):
        """发送心跳"""
        if self.reporter.heartbeat():
            self.logger.debug("心跳成功")
            return True
        else:
            self.logger.warning("心跳失败")
            return False

    def register(self):
        """注册Agent到服务器"""
        self.logger.info("正在注册Agent到服务器...")
        
        terminal_info = self.get_terminal_info()
        result = self.reporter.register_agent(terminal_info)
        
        if result:
            self.logger.info(f"Agent注册成功: {self.agent_id}")
            return True
        else:
            self.logger.error("Agent注册失败")
            return False

    def _collect_loop(self):
        """数据采集循环"""
        collect_interval = self.config.get('collect_interval', 60)
        
        while self.running and not self.stop_event.is_set():
            try:
                # 采集数据
                data = self.collect_data()
                
                # 运行安全基线检查
                baseline_results = self.run_security_check(
                    data.get('processes', []),
                    data.get('ports', []),
                    data.get('packages', [])
                )
                
                # 保存数据到本地
                self.save_data(data)
                
                # 保存安全基线检查结果
                if self.storage:
                    for result in baseline_results:
                        self.storage.save_security_baseline(
                            self.agent_id,
                            result.get('check_type'),
                            result.get('result'),
                            result.get('details', {}),
                            result.get('severity', 'info')
                        )
                
                # 保存告警信息
                if self.storage:
                    alerts = data.get('alerts', [])
                    for alert in alerts:
                        self.storage.save_alert(
                            self.agent_id,
                            alert.get('alert_type'),
                            alert.get('severity'),
                            alert.get('title'),
                            alert.get('description'),
                            alert.get('details', {})
                        )
                
                self.stop_event.wait(collect_interval)
                
            except Exception as e:
                self.logger.error(f"数据采集循环错误: {e}")
                self.stop_event.wait(collect_interval)

    def _report_loop(self):
        """数据上报循环"""
        report_interval = self.config.get('report_interval', 300)
        
        while self.running and not self.stop_event.is_set():
            try:
                # 从本地数据库获取最新数据
                if self.storage:
                    data = self.storage.get_unreported_data(self.agent_id)
                    
                    # 上报数据
                    if data:
                        baseline_results = data.get('security_baseline', [])
                        self.report_data(data, baseline_results)
                
                self.stop_event.wait(report_interval)
                
            except Exception as e:
                self.logger.error(f"数据上报循环错误: {e}")
                self.stop_event.wait(report_interval)

    def _heartbeat_loop(self):
        """心跳循环"""
        heartbeat_interval = self.config.get('heartbeat_interval', 60)
        
        while self.running and not self.stop_event.is_set():
            try:
                self.heartbeat()
                self.stop_event.wait(heartbeat_interval)
            except Exception as e:
                self.logger.error(f"心跳循环错误: {e}")
                self.stop_event.wait(heartbeat_interval)

    def start(self):
        """启动Agent"""
        self.logger.info(f"终端安全监控Agent启动中... (ID: {self.agent_id})")
        
        # 注册Agent
        if not self.register():
            self.logger.warning("Agent注册失败，继续运行...")
        
        # 启动网络监控
        if self.config.get('enable_network_monitor', True):
            self.network_monitor.start_monitoring(interval=5)
            self.logger.info("网络监控已启动")
        
        # 启动数据采集线程
        self.running = True
        self.collect_thread = Thread(target=self._collect_loop, daemon=True)
        self.collect_thread.start()
        
        # 启动数据上报线程
        self.report_thread = Thread(target=self._report_loop, daemon=True)
        self.report_thread.start()
        
        # 启动心跳线程
        self.heartbeat_thread = Thread(target=self._heartbeat_loop, daemon=True)
        self.heartbeat_thread.start()
        
        self.logger.info("Agent启动完成")

    def stop(self):
        """停止Agent"""
        self.logger.info("正在停止Agent...")
        
        self.running = False
        self.stop_event.set()
        
        # 停止网络监控
        self.network_monitor.stop_monitoring()
        
        # 关闭数据库连接
        if self.storage:
            self.storage.close()
        
        # 关闭HTTP上报器
        self.reporter.close()
        
        self.logger.info("Agent已停止")

    def run(self):
        """运行Agent（阻塞）"""
        self.start()
        
        try:
            while self.running:
                time.sleep(1)
        except KeyboardInterrupt:
            self.stop()


def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description='终端安全监控Agent')
    parser.add_argument('-c', '--config', default='config/agent_config.json',
                       help='配置文件路径')
    parser.add_argument('--register-only', action='store_true',
                       help='仅注册Agent')
    
    args = parser.parse_args()
    
    # 检查是否以root权限运行
    if os.geteuid() != 0:
        print("警告: 建议以root权限运行以获取完整的系统信息")
    
    agent = TerminalAgent(args.config)
    
    if args.register_only:
        agent.register()
    else:
        agent.run()


if __name__ == '__main__':
    main()
