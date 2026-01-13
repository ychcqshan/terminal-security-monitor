"""
安全基线检查器
基于预定义规则进行安全基线检查
"""
from typing import List, Dict
from datetime import datetime
import subprocess
import os


class BaselineChecker:
    """安全基线检查器"""

    def __init__(self):
        self.rules = self._load_default_rules()

    def _load_default_rules(self) -> Dict:
        """加载默认的安全基线规则"""
        return {
            'process': {
                'suspicious_processes': {
                    'enabled': True,
                    'severity': 'high',
                    'description': '检查是否存在可疑进程'
                },
                'high_privilege_processes': {
                    'enabled': True,
                    'severity': 'medium',
                    'description': '检查以root/管理员权限运行的进程'
                }
            },
            'port': {
                'suspicious_ports': {
                    'enabled': True,
                    'severity': 'high',
                    'description': '检查是否开放可疑端口'
                },
                'bind_all_interfaces': {
                    'enabled': True,
                    'severity': 'medium',
                    'description': '检查是否绑定到所有网络接口'
                }
            },
            'system': {
                'ssh_config': {
                    'enabled': True,
                    'severity': 'high',
                    'description': '检查SSH配置'
                },
                'firewall_status': {
                    'enabled': True,
                    'severity': 'high',
                    'description': '检查防火墙状态'
                },
                'system_updates': {
                    'enabled': True,
                    'severity': 'medium',
                    'description': '检查系统更新状态'
                },
                'password_policy': {
                    'enabled': True,
                    'severity': 'medium',
                    'description': '检查密码策略'
                }
            },
            'network': {
                'dns_config': {
                    'enabled': True,
                    'severity': 'low',
                    'description': '检查DNS配置'
                },
                'network_interfaces': {
                    'enabled': True,
                    'severity': 'low',
                    'description': '检查网络接口配置'
                }
            }
        }

    def check_all(self, processes: List[Dict], ports: List[Dict], 
                 packages: List[Dict]) -> List[Dict]:
        """
        执行所有安全基线检查
        
        Args:
            processes: 进程信息列表
            ports: 端口信息列表
            packages: 安装程序列表
            
        Returns:
            List[Dict]: 检查结果列表
        """
        results = []
        
        # 进程检查
        if self.rules['process']['suspicious_processes']['enabled']:
            results.extend(self._check_suspicious_processes(processes))
        
        if self.rules['process']['high_privilege_processes']['enabled']:
            results.extend(self._check_high_privilege_processes(processes))
        
        # 端口检查
        if self.rules['port']['suspicious_ports']['enabled']:
            results.extend(self._check_suspicious_ports(ports))
        
        if self.rules['port']['bind_all_interfaces']['enabled']:
            results.extend(self._check_bind_all_interfaces(ports))
        
        # 系统检查
        if self.rules['system']['ssh_config']['enabled']:
            results.append(self._check_ssh_config())
        
        if self.rules['system']['firewall_status']['enabled']:
            results.append(self._check_firewall_status())
        
        if self.rules['system']['system_updates']['enabled']:
            results.append(self._check_system_updates(packages))
        
        if self.rules['system']['password_policy']['enabled']:
            results.append(self._check_password_policy())
        
        # 网络检查
        if self.rules['network']['dns_config']['enabled']:
            results.append(self._check_dns_config())
        
        if self.rules['network']['network_interfaces']['enabled']:
            results.append(self._check_network_interfaces())
        
        return results

    def _check_suspicious_processes(self, processes: List[Dict]) -> List[Dict]:
        """检查可疑进程"""
        suspicious_processes = []
        suspicious_patterns = [
            'backdoor', 'rootkit', 'keylog', 'sniffer', 'scanner',
            'inject', 'crack', 'hack', 'malware', 'trojan', 'miner',
            'ncat', 'nc -l', 'socat', 'netcat', 'tcpdump -w'
        ]
        
        for proc in processes:
            proc_name = proc.get('name', '').lower()
            cmdline = proc.get('cmdline', '').lower()
            
            if any(pattern in proc_name or pattern in cmdline for pattern in suspicious_patterns):
                suspicious_processes.append({
                    'check_type': 'process',
                    'check_name': 'suspicious_processes',
                    'result': 'fail',
                    'severity': self.rules['process']['suspicious_processes']['severity'],
                    'description': f'发现可疑进程: {proc.get("name")} (PID: {proc.get("pid")})',
                    'details': proc,
                    'check_time': datetime.now().isoformat()
                })
        
        if not suspicious_processes:
            suspicious_processes.append({
                'check_type': 'process',
                'check_name': 'suspicious_processes',
                'result': 'pass',
                'severity': 'info',
                'description': '未发现可疑进程',
                'details': {'total_processes': len(processes)},
                'check_time': datetime.now().isoformat()
            })
        
        return suspicious_processes

    def _check_high_privilege_processes(self, processes: List[Dict]) -> List[Dict]:
        """检查高权限进程"""
        high_privilege_processes = []
        
        for proc in processes:
            username = proc.get('username', '')
            if username == 'root' or username == 'SYSTEM' or username == 'Administrator':
                # 排除系统必要进程
                if proc.get('name') not in ['systemd', 'init', 'kernel_task', 'launchd']:
                    high_privilege_processes.append({
                        'check_type': 'process',
                        'check_name': 'high_privilege_processes',
                        'result': 'warning',
                        'severity': self.rules['process']['high_privilege_processes']['severity'],
                        'description': f'高权限进程: {proc.get("name")} (PID: {proc.get("pid")})',
                        'details': proc,
                        'check_time': datetime.now().isoformat()
                    })
        
        if not high_privilege_processes:
            high_privilege_processes.append({
                'check_type': 'process',
                'check_name': 'high_privilege_processes',
                'result': 'pass',
                'severity': 'info',
                'description': '未发现异常高权限进程',
                'details': {},
                'check_time': datetime.now().isoformat()
            })
        
        return high_privilege_processes

    def _check_suspicious_ports(self, ports: List[Dict]) -> List[Dict]:
        """检查可疑端口"""
        suspicious_ports = []
        known_suspicious = [5555, 6667, 12345, 31337, 5900, 9999]
        
        for port in ports:
            if port.get('local_port') in known_suspicious:
                suspicious_ports.append({
                    'check_type': 'port',
                    'check_name': 'suspicious_ports',
                    'result': 'fail',
                    'severity': self.rules['port']['suspicious_ports']['severity'],
                    'description': f'开放可疑端口: {port.get("local_port")} ({port.get("local_address")})',
                    'details': port,
                    'check_time': datetime.now().isoformat()
                })
        
        if not suspicious_ports:
            suspicious_ports.append({
                'check_type': 'port',
                'check_name': 'suspicious_ports',
                'result': 'pass',
                'severity': 'info',
                'description': '未开放可疑端口',
                'details': {'total_ports': len(ports)},
                'check_time': datetime.now().isoformat()
            })
        
        return suspicious_ports

    def _check_bind_all_interfaces(self, ports: List[Dict]) -> List[Dict]:
        """检查绑定到所有接口的端口"""
        bind_all = []
        
        for port in ports:
            if port.get('local_address') == '0.0.0.0':
                port_num = port.get('local_port')
                # 排除常用服务端口
                if port_num not in [22, 80, 443, 3306, 5432]:
                    bind_all.append({
                        'check_type': 'port',
                        'check_name': 'bind_all_interfaces',
                        'result': 'warning',
                        'severity': self.rules['port']['bind_all_interfaces']['severity'],
                        'description': f'端口绑定到所有接口: {port_num}',
                        'details': port,
                        'check_time': datetime.now().isoformat()
                    })
        
        if not bind_all:
            bind_all.append({
                'check_type': 'port',
                'check_name': 'bind_all_interfaces',
                'result': 'pass',
                'severity': 'info',
                'description': '未发现绑定到所有接口的非常规端口',
                'details': {},
                'check_time': datetime.now().isoformat()
            })
        
        return bind_all

    def _check_ssh_config(self) -> Dict:
        """检查SSH配置"""
        try:
            ssh_config_path = '/etc/ssh/sshd_config'
            if os.path.exists(ssh_config_path):
                issues = []
                with open(ssh_config_path, 'r') as f:
                    content = f.read()
                    
                    if 'PermitRootLogin yes' in content:
                        issues.append('允许root登录')
                    
                    if 'PasswordAuthentication yes' in content:
                        issues.append('允许密码认证（建议使用密钥认证）')
                    
                    if issues:
                        return {
                            'check_type': 'system',
                            'check_name': 'ssh_config',
                            'result': 'warning',
                            'severity': self.rules['system']['ssh_config']['severity'],
                            'description': f'SSH配置存在安全问题: {", ".join(issues)}',
                            'details': {'issues': issues},
                            'check_time': datetime.now().isoformat()
                        }
            
            return {
                'check_type': 'system',
                'check_name': 'ssh_config',
                'result': 'pass',
                'severity': 'info',
                'description': 'SSH配置正常',
                'details': {},
                'check_time': datetime.now().isoformat()
            }
        except Exception as e:
            return {
                'check_type': 'system',
                'check_name': 'ssh_config',
                'result': 'skip',
                'severity': 'info',
                'description': f'SSH配置检查失败: {str(e)}',
                'details': {},
                'check_time': datetime.now().isoformat()
            }

    def _check_firewall_status(self) -> Dict:
        """检查防火墙状态"""
        try:
            # 检查ufw
            result = subprocess.run(['ufw', 'status'], capture_output=True, text=True)
            if result.returncode == 0:
                if 'Status: active' in result.stdout:
                    return {
                        'check_type': 'system',
                        'check_name': 'firewall_status',
                        'result': 'pass',
                        'severity': 'info',
                        'description': '防火墙(UFW)已启用',
                        'details': {},
                        'check_time': datetime.now().isoformat()
                    }
                else:
                    return {
                        'check_type': 'system',
                        'check_name': 'firewall_status',
                        'result': 'fail',
                        'severity': self.rules['system']['firewall_status']['severity'],
                        'description': '防火墙(UFW)未启用',
                        'details': {},
                        'check_time': datetime.now().isoformat()
                    }
            
            # 检查iptables
            result = subprocess.run(['iptables', '-L', '-n'], capture_output=True, text=True)
            if result.returncode == 0 and len(result.stdout.split('\n')) > 10:
                return {
                    'check_type': 'system',
                    'check_name': 'firewall_status',
                    'result': 'pass',
                    'severity': 'info',
                    'description': '防火墙(iptables)已配置',
                    'details': {},
                    'check_time': datetime.now().isoformat()
                }
            
            return {
                'check_type': 'system',
                'check_name': 'firewall_status',
                'result': 'fail',
                'severity': self.rules['system']['firewall_status']['severity'],
                'description': '未检测到防火墙',
                'details': {},
                'check_time': datetime.now().isoformat()
            }
        except Exception as e:
            return {
                'check_type': 'system',
                'check_name': 'firewall_status',
                'result': 'skip',
                'severity': 'info',
                'description': f'防火墙检查失败: {str(e)}',
                'details': {},
                'check_time': datetime.now().isoformat()
            }

    def _check_system_updates(self, packages: List[Dict]) -> Dict:
        """检查系统更新"""
        try:
            # 检查是否有待更新软件包
            result = subprocess.run(['apt', 'list', '--upgradable'], 
                                  capture_output=True, text=True)
            
            if result.returncode == 0:
                lines = result.stdout.strip().split('\n')
                upgradable_count = len([l for l in lines if l and 'upgradable from' in l])
                
                if upgradable_count > 0:
                    return {
                        'check_type': 'system',
                        'check_name': 'system_updates',
                        'result': 'warning',
                        'severity': self.rules['system']['system_updates']['severity'],
                        'description': f'有{upgradable_count}个软件包待更新',
                        'details': {'upgradable_count': upgradable_count},
                        'check_time': datetime.now().isoformat()
                    }
            
            return {
                'check_type': 'system',
                'check_name': 'system_updates',
                'result': 'pass',
                'severity': 'info',
                'description': '系统已是最新版本',
                'details': {},
                'check_time': datetime.now().isoformat()
            }
        except Exception as e:
            return {
                'check_type': 'system',
                'check_name': 'system_updates',
                'result': 'skip',
                'severity': 'info',
                'description': f'系统更新检查失败: {str(e)}',
                'details': {},
                'check_time': datetime.now().isoformat()
            }

    def _check_password_policy(self) -> Dict:
        """检查密码策略"""
        try:
            issues = []
            
            # 检查PAM配置
            pam_common_password = '/etc/pam.d/common-password'
            if os.path.exists(pam_common_password):
                with open(pam_common_password, 'r') as f:
                    content = f.read()
                    if 'pam_unix.so' in content and 'sha512' not in content:
                        issues.append('密码哈希算法不是SHA512')
            
            # 检查密码复杂度
            login_defs = '/etc/login.defs'
            if os.path.exists(login_defs):
                with open(login_defs, 'r') as f:
                    content = f.read()
                    pass_min_len = None
                    for line in content.split('\n'):
                        if line.startswith('PASS_MIN_LEN'):
                            pass_min_len = int(line.split()[1])
                            break
                    
                    if pass_min_len and pass_min_len < 8:
                        issues.append(f'密码最小长度过短: {pass_min_len}')
            
            if issues:
                return {
                    'check_type': 'system',
                    'check_name': 'password_policy',
                    'result': 'warning',
                    'severity': self.rules['system']['password_policy']['severity'],
                    'description': f'密码策略存在以下问题: {", ".join(issues)}',
                    'details': {'issues': issues},
                    'check_time': datetime.now().isoformat()
                }
            
            return {
                'check_type': 'system',
                'check_name': 'password_policy',
                'result': 'pass',
                'severity': 'info',
                'description': '密码策略配置正常',
                'details': {},
                'check_time': datetime.now().isoformat()
            }
        except Exception as e:
            return {
                'check_type': 'system',
                'check_name': 'password_policy',
                'result': 'skip',
                'severity': 'info',
                'description': f'密码策略检查失败: {str(e)}',
                'details': {},
                'check_time': datetime.now().isoformat()
            }

    def _check_dns_config(self) -> Dict:
        """检查DNS配置"""
        try:
            resolv_conf = '/etc/resolv.conf'
            if os.path.exists(resolv_conf):
                nameservers = []
                with open(resolv_conf, 'r') as f:
                    for line in f:
                        if line.startswith('nameserver'):
                            nameservers.append(line.split()[1])
                
                if not nameservers:
                    return {
                        'check_type': 'network',
                        'check_name': 'dns_config',
                        'result': 'fail',
                        'severity': self.rules['network']['dns_config']['severity'],
                        'description': '未配置DNS服务器',
                        'details': {},
                        'check_time': datetime.now().isoformat()
                    }
                
                return {
                    'check_type': 'network',
                    'check_name': 'dns_config',
                    'result': 'pass',
                    'severity': 'info',
                    'description': f'DNS配置正常 ({len(nameservers)}个服务器)',
                    'details': {'nameservers': nameservers},
                    'check_time': datetime.now().isoformat()
                }
            
            return {
                'check_type': 'network',
                'check_name': 'dns_config',
                'result': 'skip',
                'severity': 'info',
                'description': 'DNS配置文件不存在',
                'details': {},
                'check_time': datetime.now().isoformat()
            }
        except Exception as e:
            return {
                'check_type': 'network',
                'check_name': 'dns_config',
                'result': 'skip',
                'severity': 'info',
                'description': f'DNS配置检查失败: {str(e)}',
                'details': {},
                'check_time': datetime.now().isoformat()
            }

    def _check_network_interfaces(self) -> Dict:
        """检查网络接口配置"""
        try:
            result = subprocess.run(['ip', 'addr'], capture_output=True, text=True)
            
            if result.returncode == 0:
                interfaces = []
                lines = result.stdout.split('\n')
                for line in lines:
                    if line.strip().startswith('inet '):
                        ip = line.split()[1].split('/')[0]
                        interfaces.append(ip)
                
                if not interfaces:
                    return {
                        'check_type': 'network',
                        'check_name': 'network_interfaces',
                        'result': 'warning',
                        'severity': self.rules['network']['network_interfaces']['severity'],
                        'description': '未检测到活动的网络接口',
                        'details': {},
                        'check_time': datetime.now().isoformat()
                    }
                
                return {
                    'check_type': 'network',
                    'check_name': 'network_interfaces',
                    'result': 'pass',
                    'severity': 'info',
                    'description': f'网络接口配置正常 ({len(interfaces)}个IP)',
                    'details': {'interfaces': interfaces},
                    'check_time': datetime.now().isoformat()
                }
            
            return {
                'check_type': 'network',
                'check_name': 'network_interfaces',
                'result': 'skip',
                'severity': 'info',
                'description': '网络接口检查失败',
                'details': {},
                'check_time': datetime.now().isoformat()
            }
        except Exception as e:
            return {
                'check_type': 'network',
                'check_name': 'network_interfaces',
                'result': 'skip',
                'severity': 'info',
                'description': f'网络接口检查失败: {str(e)}',
                'details': {},
                'check_time': datetime.now().isoformat()
            }
