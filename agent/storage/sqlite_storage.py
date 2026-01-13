"""
SQLite数据存储模块
提供数据的本地存储和查询功能
"""
import sqlite3
import json
import os
from datetime import datetime
from typing import List, Dict, Optional


class SQLiteStorage:
    """SQLite存储管理器"""

    def __init__(self, db_path: str = 'agent_data.db'):
        """
        初始化SQLite存储
        
        Args:
            db_path: 数据库文件路径
        """
        self.db_path = db_path
        self.conn = None
        self._connect()
        self._create_tables()

    def _connect(self):
        """建立数据库连接"""
        try:
            self.conn = sqlite3.connect(self.db_path, check_same_thread=False)
            self.conn.row_factory = sqlite3.Row  # 返回字典格式
            print(f"成功连接到数据库: {self.db_path}")
        except Exception as e:
            print(f"连接数据库失败: {e}")
            raise

    def _create_tables(self):
        """创建数据表"""
        cursor = self.conn.cursor()
        
        # 终端信息表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS terminal_info (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                hostname TEXT,
                ip_address TEXT,
                mac_address TEXT,
                os_type TEXT,
                os_version TEXT,
                cpu_count INTEGER,
                total_memory INTEGER,
                agent_id TEXT,
                update_time TEXT,
                UNIQUE(agent_id)
            )
        ''')
        
        # 进程信息表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS processes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                agent_id TEXT,
                pid INTEGER,
                name TEXT,
                username TEXT,
                status TEXT,
                cpu_percent REAL,
                memory_percent REAL,
                create_time TEXT,
                num_threads INTEGER,
                connections INTEGER,
                cmdline TEXT,
                exe TEXT,
                collect_time TEXT
            )
        ''')
        
        # 端口信息表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS ports (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                agent_id TEXT,
                local_address TEXT,
                local_port INTEGER,
                protocol TEXT,
                status TEXT,
                pid INTEGER,
                process_name TEXT,
                collect_time TEXT
            )
        ''')
        
        # 网络连接表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS network_connections (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                agent_id TEXT,
                local_address TEXT,
                local_port INTEGER,
                remote_address TEXT,
                remote_port INTEGER,
                protocol TEXT,
                status TEXT,
                pid INTEGER,
                process_name TEXT,
                collect_time TEXT
            )
        ''')
        
        # 安装程序表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS packages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                agent_id TEXT,
                name TEXT,
                version TEXT,
                manager TEXT,
                architecture TEXT,
                collect_time TEXT
            )
        ''')
        
        # 网络拓扑表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS network_topology (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                agent_id TEXT,
                nodes TEXT,
                links TEXT,
                network_stats TEXT,
                collect_time TEXT
            )
        ''')
        
        # 流量统计表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS traffic_stats (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                agent_id TEXT,
                interface TEXT,
                bytes_sent INTEGER,
                bytes_recv INTEGER,
                packets_sent INTEGER,
                packets_recv INTEGER,
                error_in INTEGER,
                error_out INTEGER,
                collect_time TEXT
            )
        ''')
        
        # 安全基线检查结果表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS security_baseline (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                agent_id TEXT,
                check_type TEXT,
                result TEXT,
                details TEXT,
                severity TEXT,
                check_time TEXT
            )
        ''')
        
        # 告警表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS alerts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                agent_id TEXT,
                alert_type TEXT,
                severity TEXT,
                title TEXT,
                description TEXT,
                details TEXT,
                status TEXT DEFAULT 'open',
                create_time TEXT,
                resolve_time TEXT
            )
        ''')
        
        # 创建索引
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_processes_agent_time ON processes(agent_id, collect_time)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_ports_agent_time ON ports(agent_id, collect_time)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_network_agent_time ON network_connections(agent_id, collect_time)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_alerts_agent_status ON alerts(agent_id, status)')
        
        self.conn.commit()
        print("数据表创建成功")

    def save_terminal_info(self, agent_id: str, info: Dict):
        """
        保存终端信息
        
        Args:
            agent_id: Agent ID
            info: 终端信息字典
        """
        cursor = self.conn.cursor()
        try:
            cursor.execute('''
                INSERT OR REPLACE INTO terminal_info 
                (hostname, ip_address, mac_address, os_type, os_version, 
                 cpu_count, total_memory, agent_id, update_time)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                info.get('hostname'),
                info.get('ip_address'),
                info.get('mac_address'),
                info.get('os_type'),
                info.get('os_version'),
                info.get('cpu_count'),
                info.get('total_memory'),
                agent_id,
                datetime.now().isoformat()
            ))
            self.conn.commit()
        except Exception as e:
            print(f"保存终端信息失败: {e}")

    def save_processes(self, agent_id: str, processes: List[Dict]):
        """
        保存进程信息
        
        Args:
            agent_id: Agent ID
            processes: 进程信息列表
        """
        cursor = self.conn.cursor()
        try:
            # 删除旧数据
            cursor.execute('DELETE FROM processes WHERE agent_id = ?', (agent_id,))
            
            # 插入新数据
            for proc in processes:
                cursor.execute('''
                    INSERT INTO processes 
                    (agent_id, pid, name, username, status, cpu_percent, memory_percent,
                     create_time, num_threads, connections, cmdline, exe, collect_time)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    agent_id,
                    proc.get('pid'),
                    proc.get('name'),
                    proc.get('username'),
                    proc.get('status'),
                    proc.get('cpu_percent'),
                    proc.get('memory_percent'),
                    proc.get('create_time'),
                    proc.get('num_threads'),
                    proc.get('connections'),
                    proc.get('cmdline'),
                    proc.get('exe'),
                    proc.get('collect_time')
                ))
            self.conn.commit()
            print(f"保存了 {len(processes)} 条进程记录")
        except Exception as e:
            print(f"保存进程信息失败: {e}")

    def save_ports(self, agent_id: str, ports: List[Dict]):
        """保存端口信息"""
        cursor = self.conn.cursor()
        try:
            cursor.execute('DELETE FROM ports WHERE agent_id = ?', (agent_id,))
            
            for port in ports:
                cursor.execute('''
                    INSERT INTO ports 
                    (agent_id, local_address, local_port, protocol, status, pid, 
                     process_name, collect_time)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    agent_id,
                    port.get('local_address'),
                    port.get('local_port'),
                    port.get('protocol'),
                    port.get('status'),
                    port.get('pid'),
                    port.get('process_name'),
                    port.get('collect_time')
                ))
            self.conn.commit()
            print(f"保存了 {len(ports)} 条端口记录")
        except Exception as e:
            print(f"保存端口信息失败: {e}")

    def save_network_connections(self, agent_id: str, connections: List[Dict]):
        """保存网络连接信息"""
        cursor = self.conn.cursor()
        try:
            cursor.execute('DELETE FROM network_connections WHERE agent_id = ?', (agent_id,))
            
            for conn in connections:
                cursor.execute('''
                    INSERT INTO network_connections 
                    (agent_id, local_address, local_port, remote_address, 
                     remote_port, protocol, status, pid, process_name, collect_time)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    agent_id,
                    conn.get('local_address'),
                    conn.get('local_port'),
                    conn.get('remote_address'),
                    conn.get('remote_port'),
                    conn.get('protocol'),
                    conn.get('status'),
                    conn.get('pid'),
                    conn.get('process_name'),
                    conn.get('collect_time')
                ))
            self.conn.commit()
            print(f"保存了 {len(connections)} 条网络连接记录")
        except Exception as e:
            print(f"保存网络连接信息失败: {e}")

    def save_packages(self, agent_id: str, packages: List[Dict]):
        """保存安装程序信息"""
        cursor = self.conn.cursor()
        try:
            cursor.execute('DELETE FROM packages WHERE agent_id = ?', (agent_id,))
            
            for pkg in packages:
                cursor.execute('''
                    INSERT INTO packages 
                    (agent_id, name, version, manager, architecture, collect_time)
                    VALUES (?, ?, ?, ?, ?, ?)
                ''', (
                    agent_id,
                    pkg.get('name'),
                    pkg.get('version'),
                    pkg.get('manager'),
                    pkg.get('architecture'),
                    pkg.get('collect_time')
                ))
            self.conn.commit()
            print(f"保存了 {len(packages)} 条安装程序记录")
        except Exception as e:
            print(f"保存安装程序信息失败: {e}")

    def save_network_topology(self, agent_id: str, topology: Dict):
        """保存网络拓扑数据"""
        cursor = self.conn.cursor()
        try:
            cursor.execute('''
                INSERT INTO network_topology 
                (agent_id, nodes, links, network_stats, collect_time)
                VALUES (?, ?, ?, ?, ?)
            ''', (
                agent_id,
                json.dumps(topology.get('nodes', [])),
                json.dumps(topology.get('links', [])),
                json.dumps(topology.get('network_stats', {})),
                datetime.now().isoformat()
            ))
            self.conn.commit()
        except Exception as e:
            print(f"保存网络拓扑失败: {e}")

    def save_traffic_stats(self, agent_id: str, stats: Dict):
        """保存流量统计信息"""
        cursor = self.conn.cursor()
        try:
            for interface, data in stats.get('interfaces', {}).items():
                cursor.execute('''
                    INSERT INTO traffic_stats 
                    (agent_id, interface, bytes_sent, bytes_recv, packets_sent,
                     packets_recv, error_in, error_out, collect_time)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    agent_id,
                    interface,
                    data.get('bytes_sent'),
                    data.get('bytes_recv'),
                    data.get('packets_sent'),
                    data.get('packets_recv'),
                    data.get('error_in'),
                    data.get('error_out'),
                    stats.get('collect_time')
                ))
            self.conn.commit()
        except Exception as e:
            print(f"保存流量统计失败: {e}")

    def save_security_baseline(self, agent_id: str, check_type: str, 
                              result: str, details: Dict, severity: str = 'medium'):
        """保存安全基线检查结果"""
        cursor = self.conn.cursor()
        try:
            cursor.execute('''
                INSERT INTO security_baseline 
                (agent_id, check_type, result, details, severity, check_time)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (
                agent_id,
                check_type,
                result,
                json.dumps(details),
                severity,
                datetime.now().isoformat()
            ))
            self.conn.commit()
        except Exception as e:
            print(f"保存安全基线检查结果失败: {e}")

    def save_alert(self, agent_id: str, alert_type: str, severity: str,
                   title: str, description: str, details: Dict):
        """保存告警信息"""
        cursor = self.conn.cursor()
        try:
            cursor.execute('''
                INSERT INTO alerts 
                (agent_id, alert_type, severity, title, description, details, create_time)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (
                agent_id,
                alert_type,
                severity,
                title,
                description,
                json.dumps(details),
                datetime.now().isoformat()
            ))
            self.conn.commit()
        except Exception as e:
            print(f"保存告警失败: {e}")

    def get_latest_data(self, agent_id: str, table: str, limit: int = 100) -> List[Dict]:
        """
        获取最新数据
        
        Args:
            agent_id: Agent ID
            table: 表名
            limit: 返回数量限制
            
        Returns:
            List[Dict]: 数据列表
        """
        cursor = self.conn.cursor()
        try:
            cursor.execute(f'''
                SELECT * FROM {table} 
                WHERE agent_id = ?
                ORDER BY id DESC
                LIMIT ?
            ''', (agent_id, limit))
            return [dict(row) for row in cursor.fetchall()]
        except Exception as e:
            print(f"获取数据失败: {e}")
            return []

    def get_unreported_data(self, agent_id: str) -> Dict:
        """
        获取未上报的数据
        
        Returns:
            Dict: 包含所有未上报数据的字典
        """
        data = {
            'terminal_info': self.get_latest_data(agent_id, 'terminal_info', 1),
            'processes': self.get_latest_data(agent_id, 'processes', 500),
            'ports': self.get_latest_data(agent_id, 'ports', 100),
            'network_connections': self.get_latest_data(agent_id, 'network_connections', 200),
            'packages': self.get_latest_data(agent_id, 'packages', 1000),
            'network_topology': self.get_latest_data(agent_id, 'network_topology', 1),
            'traffic_stats': self.get_latest_data(agent_id, 'traffic_stats', 50),
            'security_baseline': self.get_latest_data(agent_id, 'security_baseline', 100),
            'alerts': self.get_latest_data(agent_id, 'alerts', 50)
        }
        return data

    def cleanup_old_data(self, days: int = 7):
        """
        清理旧数据
        
        Args:
            days: 保留天数
        """
        cursor = self.conn.cursor()
        try:
            cursor.execute(f"DELETE FROM processes WHERE datetime(collect_time) < datetime('now', '-{days} days')")
            cursor.execute(f"DELETE FROM ports WHERE datetime(collect_time) < datetime('now', '-{days} days')")
            cursor.execute(f"DELETE FROM network_connections WHERE datetime(collect_time) < datetime('now', '-{days} days')")
            cursor.execute(f"DELETE FROM traffic_stats WHERE datetime(collect_time) < datetime('now', '-{days} days')")
            cursor.execute(f"DELETE FROM alerts WHERE datetime(create_time) < datetime('now', '-{days} days')")
            self.conn.commit()
            print(f"已清理{days}天前的旧数据")
        except Exception as e:
            print(f"清理旧数据失败: {e}")

    def close(self):
        """关闭数据库连接"""
        if self.conn:
            self.conn.close()
            print("数据库连接已关闭")
