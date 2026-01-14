"""
HTTP数据上报模块
负责将采集的数据上报到后台服务器
"""
import requests
import json
import time
from typing import Dict, Optional
from datetime import datetime


class HTTPReporter:
    """HTTP数据上报器"""

    def __init__(self, server_url: str, agent_id: str, timeout: int = 30):
        """
        初始化HTTP上报器
        
        Args:
            server_url: 后台服务器URL
            agent_id: Agent ID
            timeout: 请求超时时间（秒）
        """
        self.server_url = server_url.rstrip('/')
        self.agent_id = agent_id
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({
            'Content-Type': 'application/json',
            'User-Agent': f'TerminalSecurityAgent/{agent_id}'
        })

    def register_agent(self, terminal_info: Dict) -> Optional[Dict]:
        """
        注册Agent到后台服务器
        
        Args:
            terminal_info: 终端信息
            
        Returns:
            Dict: 服务器响应，失败返回None
        """
        url = f"{self.server_url}/api/agents/register"
        
        payload = {
            'agent_id': self.agent_id,
            'terminal_info': terminal_info,
            'register_time': datetime.now().isoformat()
        }
        
        try:
            response = self.session.post(url, json=payload, timeout=self.timeout)
            response.raise_for_status()
            result = response.json()
            print(f"Agent注册成功: {result}")
            return result
        except requests.exceptions.RequestException as e:
            print(f"Agent注册失败: {e}")
            return None

    def report_data(self, data: Dict) -> bool:
        """
        上报采集的数据
        
        Args:
            data: 采集的数据
            
        Returns:
            bool: 上报是否成功
        """
        url = f"{self.server_url}/api/agents/{self.agent_id}/data"
        
        payload = {
            'agent_id': self.agent_id,
            'report_time': datetime.now().isoformat(),
            'data': data
        }
        
        try:
            response = self.session.post(url, json=payload, timeout=self.timeout)
            response.raise_for_status()
            result = response.json()
            print(f"数据上报成功: {result.get('message', 'OK')}")
            return True
        except requests.exceptions.RequestException as e:
            print(f"数据上报失败: {e}")
            return False

    def report_process_data(self, processes: list) -> bool:
        """上报进程数据"""
        return self.report_data({
            'type': 'processes',
            'data': processes
        })

    def report_port_data(self, ports: list) -> bool:
        """上报端口数据"""
        return self.report_data({
            'type': 'ports',
            'data': ports
        })

    def report_network_data(self, network_data: dict) -> bool:
        """上报网络数据"""
        return self.report_data({
            'type': 'network',
            'data': network_data
        })

    def report_package_data(self, packages: list) -> bool:
        """上报安装程序数据"""
        return self.report_data({
            'type': 'packages',
            'data': packages
        })

    def report_security_baseline(self, baseline_results: list) -> bool:
        """上报安全基线检查结果"""
        return self.report_data({
            'type': 'security_baseline',
            'data': baseline_results
        })

    def report_alert(self, alert: dict) -> bool:
        """上报告警信息"""
        return self.report_data({
            'type': 'alert',
            'data': alert
        })

    def report_network_topology(self, topology: dict) -> bool:
        """上报网络拓扑数据"""
        return self.report_data({
            'type': 'network_topology',
            'data': topology
        })

    def report_traffic_stats(self, stats: dict) -> bool:
        """上报流量统计数据"""
        return self.report_data({
            'type': 'traffic_stats',
            'data': stats
        })

    def heartbeat(self) -> bool:
        """
        发送心跳包
        
        Returns:
            bool: 心跳是否成功
        """
        url = f"{self.server_url}/api/agents/{self.agent_id}/heartbeat"
        
        payload = {
            'agent_id': self.agent_id,
            'heartbeat_time': datetime.now().isoformat()
        }
        
        try:
            response = self.session.post(url, json=payload, timeout=self.timeout)
            response.raise_for_status()
            return True
        except requests.exceptions.RequestException as e:
            print(f"心跳失败: {e}")
            return False

    def get_config(self) -> Optional[Dict]:
        """
        从服务器获取配置
        
        Returns:
            Dict: 配置信息，失败返回None
        """
        url = f"{self.server_url}/api/agents/{self.agent_id}/config"
        
        try:
            response = self.session.get(url, timeout=self.timeout)
            response.raise_for_status()
            result = response.json()
            return result.get('config')
        except requests.exceptions.RequestException as e:
            print(f"获取配置失败: {e}")
            return None

    def get_baseline_rules(self) -> Optional[Dict]:
        """
        获取安全基线规则
        
        Returns:
            Dict: 基线规则，失败返回None
        """
        url = f"{self.server_url}/api/baseline/rules"
        
        try:
            response = self.session.get(url, timeout=self.timeout)
            response.raise_for_status()
            result = response.json()
            return result.get('rules')
        except requests.exceptions.RequestException as e:
            print(f"获取基线规则失败: {e}")
            return None

    def check_server_status(self) -> bool:
        """
        检查服务器状态
        
        Returns:
            bool: 服务器是否可用
        """
        url = f"{self.server_url}/api/health"
        
        try:
            response = self.session.get(url, timeout=5)
            response.raise_for_status()
            return True
        except requests.exceptions.RequestException:
            return False

    def report_batch(self, data_list: list) -> bool:
        """
        批量上报数据
        
        Args:
            data_list: 数据列表
            
        Returns:
            bool: 批量上报是否成功
        """
        url = f"{self.server_url}/api/agents/{self.agent_id}/batch"
        
        payload = {
            'agent_id': self.agent_id,
            'report_time': datetime.now().isoformat(),
            'data_list': data_list
        }
        
        try:
            response = self.session.post(url, json=payload, timeout=self.timeout * 2)
            response.raise_for_status()
            result = response.json()
            print(f"批量上报成功: {len(data_list)} 条数据")
            return True
        except requests.exceptions.RequestException as e:
            print(f"批量上报失败: {e}")
            return False

    def close(self):
        """关闭HTTP会话"""
        self.session.close()
