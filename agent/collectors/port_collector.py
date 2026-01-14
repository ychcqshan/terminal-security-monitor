"""
端口信息采集模块
采集系统开放的端口和对应的服务
"""
import psutil
from datetime import datetime
from typing import List, Dict
import socket


class PortCollector:
    """端口信息采集器"""

    def __init__(self):
        pass

    def collect(self) -> List[Dict]:
        """
        采集所有开放的端口信息
        
        Returns:
            List[Dict]: 端口信息列表
        """
        ports = []
        
        try:
            # 获取所有网络连接
            connections = psutil.net_connections(kind='inet')
            
            for conn in connections:
                if conn.status == 'LISTEN':
                    port_info = {
                        'local_address': conn.laddr.ip,
                        'local_port': conn.laddr.port,
                        'protocol': 'tcp' if conn.type == socket.SOCK_STREAM else 'udp',
                        'status': conn.status,
                        'pid': conn.pid if conn.pid else None,
                        'remote_address': conn.raddr.ip if conn.raddr else None,
                        'remote_port': conn.raddr.port if conn.raddr else None,
                        'collect_time': datetime.now().isoformat()
                    }
                    
                    # 尝试获取进程信息
                    if conn.pid:
                        try:
                            proc = psutil.Process(conn.pid)
                            port_info['process_name'] = proc.name()
                            port_info['process_exe'] = proc.exe() if proc.exe() else ''
                            port_info['process_cmdline'] = ' '.join(proc.cmdline()) if proc.cmdline() else ''
                        except (psutil.NoSuchProcess, psutil.AccessDenied):
                            pass
                    
                    ports.append(port_info)
            
            # 按端口号排序
            ports.sort(key=lambda x: x['local_port'])
            
        except Exception as e:
            print(f"端口采集失败: {e}")
        
        return ports

    def get_active_connections(self) -> List[Dict]:
        """
        获取活跃的网络连接（非监听状态）
        
        Returns:
            List[Dict]: 连接信息列表
        """
        connections = []
        
        try:
            conns = psutil.net_connections(kind='inet')
            
            for conn in conns:
                if conn.status != 'LISTEN':
                    conn_info = {
                        'local_address': conn.laddr.ip if conn.laddr else None,
                        'local_port': conn.laddr.port if conn.laddr else None,
                        'remote_address': conn.raddr.ip if conn.raddr else None,
                        'remote_port': conn.raddr.port if conn.raddr else None,
                        'protocol': 'tcp' if conn.type == socket.SOCK_STREAM else 'udp',
                        'status': conn.status,
                        'pid': conn.pid if conn.pid else None,
                        'collect_time': datetime.now().isoformat()
                    }
                    
                    if conn.pid:
                        try:
                            proc = psutil.Process(conn.pid)
                            conn_info['process_name'] = proc.name()
                        except (psutil.NoSuchProcess, psutil.AccessDenied):
                            pass
                    
                    connections.append(conn_info)
            
        except Exception as e:
            print(f"获取活跃连接失败: {e}")
        
        return connections

    def check_suspicious_ports(self) -> List[Dict]:
        """
        检查可疑的开放端口
        
        Returns:
            List[Dict]: 可疑端口列表
        """
        suspicious = []
        open_ports = self.collect()
        
        # 常见可疑端口列表
        suspicious_ports = [
            5555,  # ADB (Android Debug Bridge)
            6667,  # IRC
            12345,  # NetBus
            31337,  # Back Orifice
            5900,  # VNC (如果意外开启)
            3389,  # RDP (如果是非Windows系统)
        ]
        
        for port in open_ports:
            # 检查是否是已知可疑端口
            if port['local_port'] in suspicious_ports:
                suspicious.append({
                    **port,
                    'reason': f'开放了可疑端口: {port["local_port"]}'
                })
                continue
            
            # 检查是否是root进程开放的高端口
            if port['pid'] and port['local_port'] > 1024:
                try:
                    proc = psutil.Process(port['pid'])
                    if proc.username() == 'root':
                        suspicious.append({
                            **port,
                            'reason': f'root进程开放了高端口: {port["local_port"]}'
                        })
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    pass
            
            # 检查是否绑定到0.0.0.0（所有接口）
            if port['local_address'] == '0.0.0.0' and port['local_port'] not in [80, 443, 22]:
                suspicious.append({
                    **port,
                    'reason': f'绑定到所有网络接口: {port["local_address"]}:{port["local_port"]}'
                })
        
        return suspicious

    def get_port_statistics(self) -> Dict:
        """
        获取端口统计信息
        
        Returns:
            Dict: 统计信息
        """
        open_ports = self.collect()
        active_conns = self.get_active_connections()
        
        # 按端口类型统计
        tcp_ports = [p for p in open_ports if p['protocol'] == 'tcp']
        udp_ports = [p for p in open_ports if p['protocol'] == 'udp']
        
        # 按端口范围统计
        well_known_ports = [p for p in open_ports if p['local_port'] < 1024]
        registered_ports = [p for p in open_ports if 1024 <= p['local_port'] < 49152]
        dynamic_ports = [p for p in open_ports if p['local_port'] >= 49152]
        
        return {
            'total_open_ports': len(open_ports),
            'total_active_connections': len(active_conns),
            'tcp_ports': len(tcp_ports),
            'udp_ports': len(udp_ports),
            'well_known_ports': len(well_known_ports),
            'registered_ports': len(registered_ports),
            'dynamic_ports': len(dynamic_ports),
            'collect_time': datetime.now().isoformat()
        }
