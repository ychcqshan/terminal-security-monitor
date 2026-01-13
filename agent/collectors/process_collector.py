"""
进程信息采集模块
采集系统中运行的进程信息
"""
import psutil
from datetime import datetime
from typing import List, Dict


class ProcessCollector:
    """进程信息采集器"""

    def __init__(self):
        pass

    def collect(self) -> List[Dict]:
        """
        采集所有进程信息
        
        Returns:
            List[Dict]: 进程信息列表
        """
        processes = []
        
        try:
            for proc in psutil.process_iter(['pid', 'name', 'username', 'status']):
                try:
                    proc_info = {
                        'pid': proc.info['pid'],
                        'name': proc.info['name'],
                        'username': proc.info['username'],
                        'status': proc.info['status'],
                        'cpu_percent': proc.cpu_percent(),
                        'memory_percent': proc.memory_percent(),
                        'create_time': datetime.fromtimestamp(proc.create_time()).isoformat(),
                        'num_threads': proc.num_threads(),
                        'connections': len(proc.connections()),
                        'cmdline': ' '.join(proc.cmdline()) if proc.cmdline() else '',
                        'exe': proc.exe() if proc.exe() else '',
                        'cwd': proc.cwd() if proc.cwd() else '',
                        'collect_time': datetime.now().isoformat()
                    }
                    processes.append(proc_info)
                except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                    continue
            
            # 按CPU使用率排序
            processes.sort(key=lambda x: x['cpu_percent'], reverse=True)
            
        except Exception as e:
            print(f"进程采集失败: {e}")
        
        return processes

    def get_process_details(self, pid: int) -> Dict:
        """
        获取指定进程的详细信息
        
        Args:
            pid: 进程ID
            
        Returns:
            Dict: 进程详细信息
        """
        try:
            proc = psutil.Process(pid)
            
            return {
                'pid': proc.pid,
                'name': proc.name(),
                'username': proc.username(),
                'status': proc.status(),
                'cpu_percent': proc.cpu_percent(interval=0.1),
                'memory_info': proc.memory_info()._asdict(),
                'memory_percent': proc.memory_percent(),
                'create_time': datetime.fromtimestamp(proc.create_time()).isoformat(),
                'num_threads': proc.num_threads(),
                'connections': [conn._asdict() for conn in proc.connections()],
                'cmdline': proc.cmdline(),
                'exe': proc.exe(),
                'cwd': proc.cwd(),
                'environ': dict(proc.environ()) if hasattr(proc, 'environ') else {},
                'open_files': [f.path for f in proc.open_files()],
                'children': [child.pid for child in proc.children()],
                'parent': proc.ppid()
            }
        except (psutil.NoSuchProcess, psutil.AccessDenied) as e:
            print(f"获取进程{pid}详细信息失败: {e}")
            return {}

    def get_top_processes(self, limit: int = 10, by: str = 'cpu') -> List[Dict]:
        """
        获取CPU或内存占用最高的进程
        
        Args:
            limit: 返回数量
            by: 排序方式 ('cpu' 或 'memory')
            
        Returns:
            List[Dict]: 进程列表
        """
        all_processes = self.collect()
        
        if by == 'memory':
            all_processes.sort(key=lambda x: x['memory_percent'], reverse=True)
        
        return all_processes[:limit]

    def check_suspicious_processes(self) -> List[Dict]:
        """
        检查可疑进程
        
        Returns:
            List[Dict]: 可疑进程列表
        """
        suspicious = []
        all_processes = self.collect()
        
        suspicious_patterns = [
            'backdoor', 'rootkit', 'keylog', 'sniffer', 'scanner',
            'inject', 'crack', 'hack', 'malware', 'trojan', 'miner'
        ]
        
        for proc in all_processes:
            # 检查进程名是否包含可疑关键词
            proc_name_lower = proc['name'].lower()
            if any(pattern in proc_name_lower for pattern in suspicious_patterns):
                suspicious.append({
                    **proc,
                    'reason': f'进程名包含可疑关键词: {proc["name"]}'
                })
                continue
            
            # 检查命令行是否包含可疑内容
            if proc['cmdline']:
                cmdline_lower = proc['cmdline'].lower()
                if any(pattern in cmdline_lower for pattern in suspicious_patterns):
                    suspicious.append({
                        **proc,
                        'reason': f'命令行包含可疑关键词: {proc["cmdline"][:100]}'
                    })
                    continue
            
            # 检查是否有隐藏进程（无可执行路径）
            if not proc['exe'] and proc['pid'] != 1:
                suspicious.append({
                    **proc,
                    'reason': '进程无可执行路径'
                })
        
        return suspicious
