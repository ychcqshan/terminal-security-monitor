"""
网络流量监控和抓包分析模块
实时监控网络流量，分析网络连接关系
"""
import psutil
import socket
import threading
import time
from datetime import datetime
from typing import List, Dict, Optional
from collections import defaultdict
import ipaddress


class NetworkMonitor:
    """网络监控器"""

    def __init__(self):
        self.monitoring = False
        self.monitor_thread = None
        self.network_data = defaultdict(lambda: {
            'total_bytes': 0,
            'total_packets': 0,
            'connections': set(),
            'last_seen': None
        })
        self.lock = threading.Lock()

    def start_monitoring(self, interval: int = 1):
        """
        开始监控网络流量
        
        Args:
            interval: 采集间隔（秒）
        """
        if self.monitoring:
            print("网络监控已在运行")
            return
        
        self.monitoring = True
        self.monitor_thread = threading.Thread(
            target=self._monitor_loop,
            args=(interval,),
            daemon=True
        )
        self.monitor_thread.start()
        print(f"网络监控已启动，间隔: {interval}秒")

    def stop_monitoring(self):
        """停止监控网络流量"""
        self.monitoring = False
        if self.monitor_thread:
            self.monitor_thread.join(timeout=5)
        print("网络监控已停止")

    def _monitor_loop(self, interval: int):
        """监控循环"""
        while self.monitoring:
            try:
                self._collect_network_data()
                time.sleep(interval)
            except Exception as e:
                print(f"网络监控错误: {e}")
                time.sleep(interval)

    def _collect_network_data(self):
        """采集网络数据"""
        try:
            # 获取所有网络连接
            connections = psutil.net_connections(kind='inet')
            
            with self.lock:
                for conn in connections:
                    if not conn.raddr:
                        continue
                    
                    local_ip = conn.laddr.ip if conn.laddr else None
                    local_port = conn.laddr.port if conn.laddr else None
                    remote_ip = conn.raddr.ip
                    remote_port = conn.raddr.port
                    
                    # 创建连接标识
                    connection_key = f"{local_ip}:{local_port}-{remote_ip}:{remote_port}"
                    
                    # 更新本地地址数据
                    if local_ip:
                        self.network_data[local_ip]['connections'].add(connection_key)
                        self.network_data[local_ip]['last_seen'] = datetime.now().isoformat()
                    
                    # 更新远程地址数据
                    if remote_ip:
                        self.network_data[remote_ip]['connections'].add(connection_key)
                        self.network_data[remote_ip]['last_seen'] = datetime.now().isoformat()
                    
                    # 获取网络接口统计
                    net_io = psutil.net_io_counters()
                    
        except Exception as e:
            print(f"采集网络数据失败: {e}")

    def get_network_topology(self) -> Dict:
        """
        获取网络拓扑结构
        
        Returns:
            Dict: 网络拓扑数据
        """
        with self.lock:
            nodes = []
            links = []
            
            # 获取本机IP
            local_ips = set()
            for name, addrs in psutil.net_if_addrs().items():
                for addr in addrs:
                    if addr.family == socket.AF_INET:
                        local_ips.add(addr.address)
            
            # 构建节点
            for ip, data in self.network_data.items():
                if not data['connections']:
                    continue
                
                is_local = ip in local_ips
                
                # 判断IP类型
                try:
                    ip_obj = ipaddress.ip_address(ip)
                    ip_type = 'public' if not ip_obj.is_private else 'private'
                except:
                    ip_type = 'unknown'
                
                node = {
                    'id': ip,
                    'label': ip,
                    'type': 'local' if is_local else 'remote',
                    'ip_type': ip_type,
                    'connections_count': len(data['connections']),
                    'last_seen': data['last_seen']
                }
                nodes.append(node)
            
            # 构建连接关系
            connection_set = set()
            for ip, data in self.network_data.items():
                for conn_key in data['connections']:
                    if conn_key not in connection_set:
                        connection_set.add(conn_key)
                        
                        # 解析连接
                        parts = conn_key.split('-')
                        if len(parts) == 2:
                            local, remote = parts
                            local_ip, local_port = local.split(':')
                            remote_ip, remote_port = remote.split(':')
                            
                            link = {
                                'source': local_ip,
                                'target': remote_ip,
                                'local_port': local_port,
                                'remote_port': remote_port,
                                'protocol': 'tcp',
                                'active': True
                            }
                            links.append(link)
            
            # 获取网络接口统计
            net_io = psutil.net_io_counters()
            
            return {
                'nodes': nodes,
                'links': links,
                'network_stats': {
                    'bytes_sent': net_io.bytes_sent,
                    'bytes_recv': net_io.bytes_recv,
                    'packets_sent': net_io.packets_sent,
                    'packets_recv': net_io.packets_recv,
                    'errin': net_io.errin,
                    'errout': net_io.errout,
                    'dropin': net_io.dropin,
                    'dropout': net_io.dropout
                },
                'collect_time': datetime.now().isoformat()
            }

    def get_traffic_statistics(self) -> Dict:
        """
        获取流量统计信息
        
        Returns:
            Dict: 流量统计数据
        """
        try:
            net_io = psutil.net_io_counters(pernic=True)
            
            interfaces = []
            for interface, stats in net_io.items():
                interface_info = {
                    'name': interface,
                    'bytes_sent': stats.bytes_sent,
                    'bytes_recv': stats.bytes_recv,
                    'packets_sent': stats.packets_sent,
                    'packets_recv': stats.packets_recv,
                    'error_in': stats.errin,
                    'error_out': stats.errout,
                    'drop_in': stats.dropin,
                    'drop_out': stats.dropout
                }
                interfaces.append(interface_info)
            
            return {
                'interfaces': interfaces,
                'total': {
                    'bytes_sent': sum(i['bytes_sent'] for i in interfaces),
                    'bytes_recv': sum(i['bytes_recv'] for i in interfaces),
                    'packets_sent': sum(i['packets_sent'] for i in interfaces),
                    'packets_recv': sum(i['packets_recv'] for i in interfaces)
                },
                'collect_time': datetime.now().isoformat()
            }
        except Exception as e:
            print(f"获取流量统计失败: {e}")
            return {}

    def get_connection_summary(self) -> Dict:
        """
        获取连接摘要信息
        
        Returns:
            Dict: 连接摘要
        """
        try:
            connections = psutil.net_connections(kind='inet')
            
            # 按状态统计
            status_count = defaultdict(int)
            remote_ips = set()
            
            for conn in connections:
                status_count[conn.status] += 1
                if conn.raddr:
                    remote_ips.add(conn.raddr.ip)
            
            # 按远程IP统计
            ip_connections = defaultdict(int)
            for conn in connections:
                if conn.raddr:
                    ip_connections[conn.raddr.ip] += 1
            
            # 获取连接最多的IP
            top_ips = sorted(
                ip_connections.items(),
                key=lambda x: x[1],
                reverse=True
            )[:10]
            
            return {
                'total_connections': len(connections),
                'status_breakdown': dict(status_count),
                'unique_remote_ips': len(remote_ips),
                'top_remote_ips': [
                    {'ip': ip, 'connections': count}
                    for ip, count in top_ips
                ],
                'collect_time': datetime.now().isoformat()
            }
        except Exception as e:
            print(f"获取连接摘要失败: {e}")
            return {}

    def detect_anomalies(self) -> List[Dict]:
        """
        检测网络异常
        
        Returns:
            List[Dict]: 异常列表
        """
        anomalies = []
        
        try:
            connections = psutil.net_connections(kind='inet')
            
            # 检查连接到可疑端口的连接
            suspicious_ports = [6667, 12345, 31337, 5900]
            for conn in connections:
                if conn.raddr and conn.raddr.port in suspicious_ports:
                    anomalies.append({
                        'type': 'suspicious_port',
                        'severity': 'high',
                        'description': f'连接到可疑端口: {conn.raddr.ip}:{conn.raddr.port}',
                        'local_address': f'{conn.laddr.ip}:{conn.laddr.port}' if conn.laddr else None,
                        'remote_address': f'{conn.raddr.ip}:{conn.raddr.port}',
                        'status': conn.status,
                        'pid': conn.pid,
                        'timestamp': datetime.now().isoformat()
                    })
            
            # 检查大量连接到同一远程IP
            ip_connections = defaultdict(int)
            for conn in connections:
                if conn.raddr:
                    ip_connections[conn.raddr.ip] += 1
            
            for ip, count in ip_connections.items():
                if count > 50:  # 超过50个连接
                    anomalies.append({
                        'type': 'excessive_connections',
                        'severity': 'medium',
                        'description': f'连接到{ip}的连接数异常: {count}',
                        'remote_ip': ip,
                        'connection_count': count,
                        'timestamp': datetime.now().isoformat()
                    })
            
            # 检查网络错误率
            net_io = psutil.net_io_counters()
            total_packets = net_io.packets_sent + net_io.packets_recv
            total_errors = net_io.errin + net_io.errout
            
            if total_packets > 0:
                error_rate = total_errors / total_packets
                if error_rate > 0.01:  # 错误率超过1%
                    anomalies.append({
                        'type': 'high_error_rate',
                        'severity': 'medium',
                        'description': f'网络错误率过高: {error_rate:.2%}',
                        'error_rate': error_rate,
                        'total_packets': total_packets,
                        'total_errors': total_errors,
                        'timestamp': datetime.now().isoformat()
                    })
            
        except Exception as e:
            print(f"检测网络异常失败: {e}")
        
        return anomalies

    def get_dns_queries(self) -> List[Dict]:
        """
        获取DNS查询信息（需要root权限和tcpdump）
        注意：这是简化版本，实际需要抓包分析
        
        Returns:
            List[Dict]: DNS查询记录
        """
        # 这里可以集成tcpdump或scapy进行真实抓包
        # 简化版本返回空列表
        return []
