#!/usr/bin/env python3
"""
模拟后端服务 - 用于测试Agent
提供简化的API接口，接收Agent上报的数据
"""
import json
import logging
from datetime import datetime
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
from threading import Lock

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# 存储Agent数据
class AgentDataStore:
    def __init__(self):
        self.agents = {}
        self.processes = {}
        self.ports = {}
        self.packages = {}
        self.baselines = {}
        self.alerts = {}
        self.lock = Lock()
    
    def report_data(self, agent_id, data):
        """上报采集的数据（通用接口）"""
        with self.lock:
            data_type = data.get('type')
            data_content = data.get('data')
            
            if data_type == 'processes':
                self.processes[agent_id] = data_content
                logger.info(f"收到进程数据: {agent_id}, 数量: {len(data_content)}")
            elif data_type == 'ports':
                self.ports[agent_id] = data_content
                logger.info(f"收到端口数据: {agent_id}, 数量: {len(data_content)}")
            elif data_type == 'packages':
                self.packages[agent_id] = data_content
                logger.info(f"收到安装包数据: {agent_id}, 数量: {len(data_content)}")
            elif data_type == 'security_baseline':
                self.baselines[agent_id] = data_content
                logger.info(f"收到基线数据: {agent_id}, 数量: {len(data_content)}")
            elif data_type == 'network':
                logger.info(f"收到网络数据: {agent_id}")
            elif data_type == 'alert':
                logger.info(f"收到告警数据: {agent_id}")
            elif data_type == 'network_topology':
                logger.info(f"收到网络拓扑数据: {agent_id}")
            elif data_type == 'traffic_stats':
                logger.info(f"收到流量统计数据: {agent_id}")
            else:
                logger.warning(f"未知数据类型: {data_type}")
            
            return {'code': 200, 'message': 'success'}
    
    def heartbeat(self, agent_id):
        """心跳"""
        with self.lock:
            if agent_id in self.agents:
                self.agents[agent_id]['last_seen'] = datetime.now().isoformat()
                logger.info(f"收到心跳: {agent_id}")
                return {'code': 200, 'message': 'success'}
            return {'code': 404, 'message': 'Agent not found'}
    
    def register_agent(self, agent_data):
        """注册或更新Agent"""
        with self.lock:
            agent_id = agent_data.get('agent_id')
            self.agents[agent_id] = {
                **agent_data,
                'status': 'ONLINE',
                'last_seen': datetime.now().isoformat()
            }
            logger.info(f"Agent注册/更新: {agent_id}")
            return {'code': 200, 'message': 'success'}
    
    def report_processes(self, agent_id, processes):
        """上报进程信息"""
        with self.lock:
            self.processes[agent_id] = processes
            logger.info(f"收到进程数据: {agent_id}, 数量: {len(processes)}")
            return {'code': 200, 'message': 'success'}
    
    def report_ports(self, agent_id, ports):
        """上报端口信息"""
        with self.lock:
            self.ports[agent_id] = ports
            logger.info(f"收到端口数据: {agent_id}, 数量: {len(ports)}")
            return {'code': 200, 'message': 'success'}
    
    def report_packages(self, agent_id, packages):
        """上报安装包信息"""
        with self.lock:
            self.packages[agent_id] = packages
            logger.info(f"收到安装包数据: {agent_id}, 数量: {len(packages)}")
            return {'code': 200, 'message': 'success'}
    
    def report_baseline(self, agent_id, baseline):
        """上报安全基线检查结果"""
        with self.lock:
            self.baselines[agent_id] = baseline
            logger.info(f"收到基线数据: {agent_id}, 数量: {len(baseline)}")
            return {'code': 200, 'message': 'success'}
    
    def get_agents(self):
        """获取所有Agent列表"""
        with self.lock:
            return {
                'code': 200,
                'message': 'success',
                'data': list(self.agents.values())
            }
    
    def get_health(self):
        """健康检查"""
        return {
            'code': 200,
            'message': 'success',
            'data': {
                'status': 'UP',
                'timestamp': datetime.now().isoformat(),
                'service': 'terminal-security-monitor-mock',
                'agents_count': len(self.agents)
            }
        }

# 全局数据存储
store = AgentDataStore()

class MockAPIHandler(BaseHTTPRequestHandler):
    """模拟API处理器"""
    
    def _send_response(self, status_code, data):
        """发送响应"""
        self.send_response(status_code)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, PUT, DELETE, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type, Authorization')
        self.end_headers()
        self.wfile.write(json.dumps(data, ensure_ascii=False).encode('utf-8'))
    
    def do_OPTIONS(self):
        """处理OPTIONS请求"""
        self._send_response(200, {})
    
    def do_GET(self):
        """处理GET请求"""
        parsed_path = urlparse(self.path)
        path = parsed_path.path
        
        logger.info(f"GET请求: {path}")
        
        # 健康检查
        if path == '/api/health':
            result = store.get_health()
            self._send_response(200, result)
        
        # 获取Agent列表
        elif path == '/api/terminals':
            result = store.get_agents()
            self._send_response(200, result)
        
        else:
            self._send_response(404, {'code': 404, 'message': 'Not Found'})
    
    def do_POST(self):
        """处理POST请求"""
        parsed_path = urlparse(self.path)
        path = parsed_path.path
        
        # 读取请求体
        content_length = int(self.headers.get('Content-Length', 0))
        body = self.rfile.read(content_length)
        
        try:
            data = json.loads(body.decode('utf-8'))
            logger.info(f"POST请求: {path}")
            
            # Agent注册
            if path == '/api/agents/register':
                result = store.register_agent(data)
                self._send_response(200, result)
            
            # 上报数据（通用接口）
            elif path.startswith('/api/agents/') and '/data' in path:
                # 提取agent_id
                parts = path.split('/')
                agent_id = parts[3]
                
                # 数据格式: {agent_id, report_time, data: {type, data}}
                logger.debug(f"接收到的原始数据: {json.dumps(data, ensure_ascii=False)[:200]}")
                
                data_wrapper = data.get('data', {})
                data_type = data_wrapper.get('type') if data_wrapper else None
                data_content = data_wrapper.get('data') if data_wrapper else None
                
                logger.debug(f"数据类型: {data_type}, 数据内容长度: {len(data_content) if data_content else 0}")
                
                if data_type == 'processes':
                    store.processes[agent_id] = data_content
                    logger.info(f"收到进程数据: {agent_id}, 数量: {len(data_content)}")
                elif data_type == 'ports':
                    store.ports[agent_id] = data_content
                    logger.info(f"收到端口数据: {agent_id}, 数量: {len(data_content)}")
                elif data_type == 'packages':
                    store.packages[agent_id] = data_content
                    logger.info(f"收到安装包数据: {agent_id}, 数量: {len(data_content)}")
                elif data_type == 'security_baseline':
                    store.baselines[agent_id] = data_content
                    logger.info(f"收到基线数据: {agent_id}, 数量: {len(data_content)}")
                elif data_type == 'network':
                    logger.info(f"收到网络数据: {agent_id}")
                elif data_type == 'alert':
                    logger.info(f"收到告警数据: {agent_id}")
                elif data_type == 'network_topology':
                    logger.info(f"收到网络拓扑数据: {agent_id}")
                elif data_type == 'traffic_stats':
                    logger.info(f"收到流量统计数据: {agent_id}")
                else:
                    logger.warning(f"未知数据类型: {data_type}")
                    logger.warning(f"完整数据: {json.dumps(data, ensure_ascii=False)[:500]}")
                
                result = {'code': 200, 'message': 'success'}
                self._send_response(200, result)
            
            # 心跳
            elif path.startswith('/api/agents/') and '/heartbeat' in path:
                parts = path.split('/')
                agent_id = parts[3]
                result = store.heartbeat(agent_id)
                self._send_response(200, result)
            
            else:
                self._send_response(404, {'code': 404, 'message': 'Not Found'})
        
        except Exception as e:
            logger.error(f"处理POST请求出错: {e}")
            self._send_response(500, {'code': 500, 'message': f'Server Error: {str(e)}'})
    
    def log_message(self, format, *args):
        """覆盖日志方法"""
        logger.info(f"{self.address_string()} - {format % args}")

def run_server(port=8080):
    """启动服务器"""
    server_address = ('', port)
    httpd = HTTPServer(server_address, MockAPIHandler)
    
    logger.info(f"模拟后端服务已启动")
    logger.info(f"监听地址: http://localhost:{port}")
    logger.info(f"API端点:")
    logger.info(f"  - GET  /api/health")
    logger.info(f"  - GET  /api/terminals")
    logger.info(f"  - POST /api/agents/register")
    logger.info(f"  - POST /api/agents/heartbeat")
    logger.info(f"  - POST /api/agents/processes")
    logger.info(f"  - POST /api/agents/ports")
    logger.info(f"  - POST /api/agents/packages")
    logger.info(f"  - POST /api/agents/baseline")
    logger.info(f"\n按 Ctrl+C 停止服务")
    
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        logger.info("服务正在停止...")
        httpd.shutdown()
        logger.info("服务已停止")

if __name__ == '__main__':
    run_server()
