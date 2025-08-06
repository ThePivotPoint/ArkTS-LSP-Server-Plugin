#!/usr/bin/env python3
"""
Windows环境下ArkTS插件诊断脚本
"""

import requests
import json
import subprocess
import sys
import os
import platform

def check_windows_environment():
    """检查Windows环境"""
    print("🔍 检查Windows环境...")
    print(f"   操作系统: {platform.system()} {platform.release()}")
    print(f"   Python版本: {sys.version}")
    print(f"   当前目录: {os.getcwd()}")
    print()

def check_vscode_installation():
    """检查VSCode安装"""
    print("🔍 检查VSCode安装...")
    try:
        result = subprocess.run(['code', '--version'], 
                              capture_output=True, text=True, timeout=10)
        if result.returncode == 0:
            version = result.stdout.strip().split('\n')[0]
            print(f"   ✅ VSCode已安装: {version}")
        else:
            print("   ❌ VSCode未安装或不在PATH中")
    except FileNotFoundError:
        print("   ❌ 找不到code命令，请确保VSCode已安装并添加到PATH")
    except Exception as e:
        print(f"   ❌ 检查VSCode时出错: {e}")
    print()

def check_extension_installation():
    """检查插件安装状态"""
    print("🔍 检查插件安装状态...")
    try:
        result = subprocess.run(['code', '--list-extensions'], 
                              capture_output=True, text=True, timeout=10)
        if result.returncode == 0:
            extensions = result.stdout.strip().split('\n')
            naily_extensions = [ext for ext in extensions if 'naily' in ext.lower()]
            if naily_extensions:
                print("   ✅ 找到Naily相关插件:")
                for ext in naily_extensions:
                    print(f"      - {ext}")
            else:
                print("   ⚠️  未找到Naily相关插件")
        else:
            print("   ❌ 无法获取插件列表")
    except Exception as e:
        print(f"   ❌ 检查插件时出错: {e}")
    print()

def check_port_3000():
    """检查端口3000状态"""
    print("🔍 检查端口3000状态...")
    try:
        result = subprocess.run(['netstat', '-ano'], 
                              capture_output=True, text=True, timeout=10)
        if result.returncode == 0:
            lines = result.stdout.strip().split('\n')
            port_3000_lines = [line for line in lines if ':3000' in line]
            if port_3000_lines:
                print("   ⚠️  端口3000被占用:")
                for line in port_3000_lines:
                    print(f"      {line.strip()}")
            else:
                print("   ✅ 端口3000未被占用")
        else:
            print("   ❌ 无法检查端口状态")
    except Exception as e:
        print(f"   ❌ 检查端口时出错: {e}")
    print()

def test_http_api():
    """测试HTTP API"""
    print("🔍 测试HTTP API...")
    try:
        response = requests.post(
            'http://localhost:3000/find-definition',
            json={'filePath': 'test.ets', 'line': 0, 'character': 0},
            timeout=5
        )
        if response.status_code == 200:
            print("   ✅ HTTP API响应正常")
            data = response.json()
            print(f"   响应数据: {json.dumps(data, indent=2, ensure_ascii=False)}")
        else:
            print(f"   ❌ HTTP API响应异常: {response.status_code}")
    except requests.exceptions.ConnectionError:
        print("   ❌ 无法连接到HTTP API (Connection refused)")
    except requests.exceptions.Timeout:
        print("   ❌ HTTP API请求超时")
    except Exception as e:
        print(f"   ❌ 测试HTTP API时出错: {e}")
    print()

def check_file_permissions():
    """检查文件权限"""
    print("🔍 检查文件权限...")
    vsix_file = "vscode-naily-ets-0.1.23.vsix"
    if os.path.exists(vsix_file):
        print(f"   ✅ 插件文件存在: {vsix_file}")
        size = os.path.getsize(vsix_file)
        print(f"   文件大小: {size:,} bytes ({size/1024/1024:.2f} MB)")
        
        # 检查文件权限
        try:
            with open(vsix_file, 'rb') as f:
                f.read(100)  # 尝试读取文件
            print("   ✅ 文件可读")
        except Exception as e:
            print(f"   ❌ 文件读取失败: {e}")
    else:
        print(f"   ❌ 插件文件不存在: {vsix_file}")
    print()

def provide_installation_commands():
    """提供安装命令"""
    print("📋 安装命令:")
    print("=" * 50)
    print("1. 卸载市场版本:")
    print("   code --uninstall-extension nailyzero.vscode-naily-ets")
    print()
    print("2. 安装本地版本:")
    print("   code --install-extension vscode-naily-ets-0.1.23.vsix")
    print()
    print("3. 验证安装:")
    print("   code --list-extensions | findstr naily")
    print()
    print("4. 重启VSCode后:")
    print("   - 打开ArkTS项目")
    print("   - 打开.ets文件")
    print("   - 检查'正在运行的扩展'")
    print()

def main():
    """主函数"""
    print("🚀 Windows环境下ArkTS插件诊断工具")
    print("=" * 60)
    print()
    
    # 执行各项检查
    check_windows_environment()
    check_vscode_installation()
    check_extension_installation()
    check_port_3000()
    check_file_permissions()
    test_http_api()
    
    # 提供安装指导
    provide_installation_commands()
    
    print("💡 如果问题仍然存在，请:")
    print("1. 以管理员身份运行VSCode")
    print("2. 检查Windows防火墙设置")
    print("3. 查看VSCode的开发者工具控制台")
    print("4. 提供详细的错误日志信息")

if __name__ == '__main__':
    main() 