#!/usr/bin/env python3
"""
ArkTS LSP 快速诊断工具
用于检查扩展状态和HTTP API服务器
"""

import requests
import subprocess
import sys
import os
import json
from typing import Dict, Any

def check_port(port: int) -> bool:
    """检查端口是否被占用"""
    try:
        result = subprocess.run(['lsof', '-i', f':{port}'], 
                              capture_output=True, text=True)
        return result.returncode == 0
    except Exception:
        return False

def test_api_endpoint(endpoint: str, data: Dict[str, Any]) -> Dict[str, Any]:
    """测试API端点"""
    try:
        response = requests.post(
            f'http://localhost:3000{endpoint}',
            json=data,
            timeout=5,
            headers={'Content-Type': 'application/json'}
        )
        return {
            'success': response.status_code == 200,
            'status_code': response.status_code,
            'response': response.json() if response.status_code == 200 else response.text
        }
    except requests.exceptions.ConnectionError:
        return {'success': False, 'error': 'Connection refused'}
    except requests.exceptions.Timeout:
        return {'success': False, 'error': 'Timeout'}
    except Exception as e:
        return {'success': False, 'error': str(e)}

def check_vscode_processes() -> bool:
    """检查VSCode进程是否运行"""
    try:
        result = subprocess.run(['pgrep', '-f', 'Code'], 
                              capture_output=True, text=True)
        return result.returncode == 0
    except Exception:
        return False

def main():
    print("🔍 ArkTS LSP 快速诊断工具")
    print("=" * 50)
    
    # 1. 检查VSCode进程
    print("1. 检查VSCode进程...")
    if check_vscode_processes():
        print("   ✅ VSCode正在运行")
    else:
        print("   ❌ VSCode未运行")
        print("   💡 请先启动VSCode")
        return
    
    # 2. 检查3000端口
    print("\n2. 检查3000端口状态...")
    if check_port(3000):
        print("   ✅ 3000端口正在使用")
        print("   📋 端口使用情况:")
        try:
            result = subprocess.run(['lsof', '-i', ':3000'], 
                                  capture_output=True, text=True)
            print(result.stdout)
        except Exception:
            pass
    else:
        print("   ❌ 3000端口未使用")
        print("   💡 扩展可能没有正确激活")
    
    # 3. 测试API端点
    print("\n3. 测试API端点...")
    
    test_data = {
        'filePath': '/tmp/test.ets',
        'line': 1,
        'character': 1
    }
    
    endpoints = [
        ('/find-definition', '定义查找'),
        ('/find-references', '引用查找'),
        ('/signature-help', '签名帮助')
    ]
    
    for endpoint, name in endpoints:
        print(f"   📋 测试 {name} ({endpoint})...")
        result = test_api_endpoint(endpoint, test_data)
        
        if result['success']:
            print(f"      ✅ {name} API正常")
        else:
            print(f"      ❌ {name} API失败")
            if 'error' in result:
                print(f"      错误: {result['error']}")
            elif 'status_code' in result:
                print(f"      状态码: {result['status_code']}")
                if 'response' in result:
                    print(f"      响应: {result['response']}")
    
    # 4. 提供建议
    print("\n📋 诊断结果和建议:")
    
    if not check_port(3000):
        print("❌ 主要问题: HTTP API服务器未启动")
        print("💡 解决方案:")
        print("   1. 确保ArkTS扩展已安装")
        print("   2. 打开一个.ets文件激活扩展")
        print("   3. 在VSCode中按 Ctrl+Shift+P，输入 'Developer: Reload Window'")
        print("   4. 检查扩展是否正确激活")
    else:
        api_working = True
        for endpoint, name in endpoints:
            result = test_api_endpoint(endpoint, test_data)
            if not result['success']:
                api_working = False
                break
        
        if api_working:
            print("✅ 所有功能正常!")
            print("💡 你现在可以:")
            print("   - 使用Python客户端调用API")
            print("   - 使用curl测试API")
            print("   - 在VSCode中使用跳转功能")
        else:
            print("⚠️  部分功能异常")
            print("💡 建议重新构建和安装扩展")
    
    print("\n🔧 手动测试命令:")
    print("curl -X POST http://localhost:3000/find-definition \\")
    print("  -H 'Content-Type: application/json' \\")
    print("  -d '{\"filePath\": \"/path/to/file.ets\", \"line\": 1, \"character\": 1}'")

if __name__ == '__main__':
    main() 