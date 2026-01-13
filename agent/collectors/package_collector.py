"""
安装程序采集模块
采集系统中安装的软件包信息
"""
import platform
import subprocess
from datetime import datetime
from typing import List, Dict


class PackageCollector:
    """安装程序采集器"""

    def __init__(self):
        self.system = platform.system().lower()

    def collect(self) -> List[Dict]:
        """
        根据操作系统采集安装的程序信息
        
        Returns:
            List[Dict]: 程序信息列表
        """
        if self.system == 'linux':
            return self._collect_linux()
        elif self.system == 'darwin':  # macOS
            return self._collect_macos()
        elif self.system == 'windows':
            return self._collect_windows()
        else:
            print(f"不支持的操作系统: {self.system}")
            return []

    def _collect_linux(self) -> List[Dict]:
        """采集Linux系统的软件包"""
        packages = []
        
        # 尝试使用dpkg (Debian/Ubuntu)
        if self._command_exists('dpkg'):
            packages.extend(self._collect_dpkg())
        
        # 尝试使用rpm (RedHat/CentOS)
        if self._command_exists('rpm'):
            packages.extend(self._collect_rpm())
        
        # 尝试使用pacman (Arch Linux)
        if self._command_exists('pacman'):
            packages.extend(self._collect_pacman())
        
        return packages

    def _collect_dpkg(self) -> List[Dict]:
        """使用dpkg采集软件包"""
        packages = []
        try:
            cmd = ['dpkg', '-l']
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            
            if result.returncode == 0:
                for line in result.stdout.split('\n')[5:]:  # 跳过前5行头部
                    if line.startswith('ii'):
                        parts = line.split()
                        if len(parts) >= 3:
                            packages.append({
                                'name': parts[1],
                                'version': parts[2],
                                'architecture': parts[3] if len(parts) > 3 else '',
                                'manager': 'dpkg',
                                'collect_time': datetime.now().isoformat()
                            })
        except Exception as e:
            print(f"dpkg采集失败: {e}")
        
        return packages

    def _collect_rpm(self) -> List[Dict]:
        """使用rpm采集软件包"""
        packages = []
        try:
            cmd = ['rpm', '-qa', '--queryformat', '%{NAME}\t%{VERSION}\t%{RELEASE}\t%{ARCH}\n']
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            
            if result.returncode == 0:
                for line in result.stdout.strip().split('\n'):
                    parts = line.split('\t')
                    if len(parts) >= 3:
                        packages.append({
                            'name': parts[0],
                            'version': parts[1],
                            'release': parts[2],
                            'architecture': parts[3] if len(parts) > 3 else '',
                            'manager': 'rpm',
                            'collect_time': datetime.now().isoformat()
                        })
        except Exception as e:
            print(f"rpm采集失败: {e}")
        
        return packages

    def _collect_pacman(self) -> List[Dict]:
        """使用pacman采集软件包"""
        packages = []
        try:
            cmd = ['pacman', '-Q']
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            
            if result.returncode == 0:
                for line in result.stdout.strip().split('\n'):
                    parts = line.split()
                    if len(parts) == 2:
                        packages.append({
                            'name': parts[0],
                            'version': parts[1],
                            'manager': 'pacman',
                            'collect_time': datetime.now().isoformat()
                        })
        except Exception as e:
            print(f"pacman采集失败: {e}")
        
        return packages

    def _collect_macos(self) -> List[Dict]:
        """采集macOS系统的软件包"""
        packages = []
        
        # 尝试使用brew
        if self._command_exists('brew'):
            packages.extend(self._collect_brew())
        
        # 系统应用
        try:
            cmd = ['system_profiler', 'SPApplicationsDataType', '-json']
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            
            if result.returncode == 0:
                import json
                data = json.loads(result.stdout)
                for app in data.get('SPApplicationsDataType', []):
                    packages.append({
                        'name': app.get('_name', ''),
                        'version': app.get('version', ''),
                        'path': app.get('path', ''),
                        'manager': 'system',
                        'collect_time': datetime.now().isoformat()
                    })
        except Exception as e:
            print(f"macOS系统应用采集失败: {e}")
        
        return packages

    def _collect_brew(self) -> List[Dict]:
        """使用brew采集软件包"""
        packages = []
        try:
            cmd = ['brew', 'list', '--versions']
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            
            if result.returncode == 0:
                for line in result.stdout.strip().split('\n'):
                    parts = line.split()
                    if len(parts) >= 2:
                        packages.append({
                            'name': parts[0],
                            'version': parts[1],
                            'manager': 'brew',
                            'collect_time': datetime.now().isoformat()
                        })
        except Exception as e:
            print(f"brew采集失败: {e}")
        
        return packages

    def _collect_windows(self) -> List[Dict]:
        """采集Windows系统的软件包"""
        packages = []
        
        try:
            # 使用WMIC查询已安装的程序
            cmd = ['wmic', 'product', 'get', 'name,version,vendor', '/format:csv']
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
            
            if result.returncode == 0:
                lines = result.stdout.strip().split('\n')
                for line in lines[1:]:  # 跳过标题行
                    parts = line.split(',')
                    if len(parts) >= 4:
                        packages.append({
                            'name': parts[1].strip('"'),
                            'version': parts[2].strip('"'),
                            'vendor': parts[3].strip('"'),
                            'manager': 'wmic',
                            'collect_time': datetime.now().isoformat()
                        })
        except Exception as e:
            print(f"Windows程序采集失败: {e}")
        
        return packages

    def _command_exists(self, cmd: str) -> bool:
        """检查命令是否存在"""
        try:
            subprocess.run(['which', cmd], capture_output=True, check=True)
            return True
        except subprocess.CalledProcessError:
            return False

    def get_security_packages(self) -> List[Dict]:
        """
        获取安全相关的软件包
        
        Returns:
            List[Dict]: 安全软件包列表
        """
        all_packages = self.collect()
        
        security_keywords = [
            'firewall', 'antivirus', 'security', 'protection', 'defense',
            'guard', 'shield', 'secure', 'auth', 'crypto', 'ssh', 'tls', 'ssl'
        ]
        
        security_packages = []
        for pkg in all_packages:
            pkg_name_lower = pkg['name'].lower()
            if any(keyword in pkg_name_lower for keyword in security_keywords):
                security_packages.append(pkg)
        
        return security_packages

    def check_vulnerable_packages(self) -> List[Dict]:
        """
        检查已知存在漏洞的软件包版本
        
        Returns:
            List[Dict]: 漏洞软件包列表
        """
        # 这里可以维护一个漏洞数据库
        # 简化版本，仅检查一些已知存在漏洞的旧版本
        vulnerable_packages = []
        all_packages = self.collect()
        
        # 示例：已知存在漏洞的旧版本
        known_vulnerabilities = {
            'openssl': {'versions': ['1.0.1', '1.0.2'], 'cve': 'CVE-2016-2107'},
            'openssh': {'versions': ['7.2p1', '7.2p2'], 'cve': 'CVE-2016-0777'},
        }
        
        for pkg in all_packages:
            pkg_name = pkg['name'].lower()
            pkg_version = pkg['version']
            
            if pkg_name in known_vulnerabilities:
                vuln_info = known_vulnerabilities[pkg_name]
                if vuln_info['versions'][0] in pkg_version or vuln_info['versions'][1] in pkg_version:
                    vulnerable_packages.append({
                        **pkg,
                        'cve': vuln_info['cve'],
                        'reason': f'存在已知漏洞版本: {pkg_version}'
                    })
        
        return vulnerable_packages
