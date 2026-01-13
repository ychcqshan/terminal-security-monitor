#!/usr/bin/env python3
"""
测试Agent数据上报格式
"""
import requests
import json
from datetime import datetime

# 模拟Agent上报的数据
server_url = 'http://localhost:8080'
agent_id = 'test-agent-sandbox'

# 注册Agent
register_url = f"{server_url}/api/agents/register"
register_data = {
    'agent_id': agent_id,
    'terminal_info': {
        'hostname': 'test-host',
        'ip_address': '192.168.1.1',
        'mac_address': '00:11:22:33:44:55',
        'os_type': 'Linux',
        'os_version': '5.15.0',
        'architecture': 'x86_64',
        'agent_id': agent_id,
        'start_time': datetime.now().isoformat()
    },
    'register_time': datetime.now().isoformat()
}

print("=== 注册Agent ===")
print(f"URL: {register_url}")
print(f"数据: {json.dumps(register_data, indent=2, ensure_ascii=False)}")
response = requests.post(register_url, json=register_data)
print(f"响应: {response.json()}")

# 上报数据（按照reporter.py的格式）
report_url = f"{server_url}/api/agents/{agent_id}/data"
report_data = {
    'agent_id': agent_id,
    'report_time': datetime.now().isoformat(),
    'data': {
        'type': 'processes',
        'data': [
            {'pid': 1, 'name': 'init', 'cpu': 0.1, 'memory': 1024},
            {'pid': 2, 'name': 'python', 'cpu': 1.2, 'memory': 5120}
        ]
    }
}

print("\n=== 上报数据 ===")
print(f"URL: {report_url}")
print(f"数据: {json.dumps(report_data, indent=2, ensure_ascii=False)}")
response = requests.post(report_url, json=report_data)
print(f"响应: {response.json()}")
