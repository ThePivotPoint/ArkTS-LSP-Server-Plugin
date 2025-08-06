#!/usr/bin/env python3
"""
自动激活ArkTS插件的脚本
解决代码命令打开项目时插件不激活的问题
"""

import subprocess
import time
import requests
import os
import sys

def open_project_and_activate_plugin(project_path, ets_file=None):
    """
    打开ArkTS项目并确保插件激活
    
    Args:
        project_path: ArkTS项目路径
        ets_file: 要打开的.ets文件路径（可选）
    """
    print(f"🚀 打开项目: {project_path}")
    
    # 1. 打开项目文件夹
    print("📁 步骤1: 打开项目文件夹...")
    subprocess.run(['code', project_path])
    time.sleep(3)
    
    # 2. 如果没有指定.ets文件，尝试找到项目中的.ets文件
    if not ets_file:
        ets_file = find_ets_file(project_path)
    
    if ets_file:
        print(f"📄 步骤2: 打开.ets文件: {ets_file}")
        subprocess.run(['code', ets_file])
        time.sleep(5)
    else:
        print("⚠️  未找到.ets文件，插件可能不会激活")
    
    # 3. 等待插件激活
    print("⏳ 步骤3: 等待插件激活...")
    if wait_for_plugin_activation():
        print("✅ 插件激活成功！")
        return True
    else:
        print("❌ 插件激活失败")
        return False

def find_ets_file(project_path):
    """在项目中查找.ets文件"""
    print(f"🔍 在项目中查找.ets文件: {project_path}")
    
    for root, dirs, files in os.walk(project_path):
        for file in files:
            if file.endswith('.ets'):
                ets_file = os.path.join(root, file)
                print(f"   找到: {ets_file}")
                return ets_file
    
    print("   ❌ 未找到.ets文件")
    return None

def wait_for_plugin_activation(max_wait=30):
    """等待插件激活"""
    print(f"⏳ 等待插件激活（最多{max_wait}秒）...")
    
    for i in range(max_wait):
        try:
            response = requests.post(
                'http://localhost:3000/find-definition',
                json={'filePath': 'test.ets', 'line': 0, 'character': 0},
                timeout=2
            )
            if response.status_code == 200:
                print(f"✅ 插件在第{i+1}秒激活")
                return True
        except requests.exceptions.ConnectionError:
            pass
        except Exception as e:
            pass
        
        # 显示进度
        if (i + 1) % 5 == 0:
            print(f"   等待中... {i+1}/{max_wait}秒")
        
        time.sleep(1)
    
    print(f"❌ 插件在{max_wait}秒内未激活")
    return False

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
            print("✅ HTTP API响应正常")
            data = response.json()
            print(f"   响应: {data}")
            return True
        else:
            print(f"❌ HTTP API响应异常: {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print("❌ 无法连接到HTTP API (Connection refused)")
        return False
    except Exception as e:
        print(f"❌ 测试HTTP API时出错: {e}")
        return False

def check_port_3000():
    """检查端口3000状态"""
    print("🔍 检查端口3000状态...")
    
    try:
        result = subprocess.run(['netstat', '-ano'], 
                              capture_output=True, text=True, timeout=10)
        if result.returncode == 0:
            if ':3000' in result.stdout:
                print("✅ 端口3000被占用，插件可能已激活")
                return True
            else:
                print("❌ 端口3000未被占用，插件未激活")
                return False
        else:
            print("❌ 无法检查端口状态")
            return False
    except Exception as e:
        print(f"❌ 检查端口时出错: {e}")
        return False

def force_reload_vscode():
    """强制重新加载VSCode"""
    print("🔄 强制重新加载VSCode...")
    
    # 关闭所有VSCode进程
    try:
        subprocess.run(['taskkill', '/F', '/IM', 'code.exe'], 
                      capture_output=True, timeout=10)
        time.sleep(2)
    except:
        pass
    
    print("✅ VSCode已重新加载")

def main():
    """主函数"""
    print("🚀 ArkTS插件自动激活工具")
    print("=" * 50)
    
    # 检查命令行参数
    if len(sys.argv) < 2:
        print("用法: python auto_activate_plugin.py <项目路径> [.ets文件路径]")
        print("示例: python auto_activate_plugin.py /path/to/arkts/project")
        print("示例: python auto_activate_plugin.py /path/to/arkts/project /path/to/file.ets")
        return
    
    project_path = sys.argv[1]
    ets_file = sys.argv[2] if len(sys.argv) > 2 else None
    
    # 检查项目路径是否存在
    if not os.path.exists(project_path):
        print(f"❌ 项目路径不存在: {project_path}")
        return
    
    print(f"📁 项目路径: {project_path}")
    if ets_file:
        print(f"📄 .ets文件: {ets_file}")
    print()
    
    # 检查当前状态
    print("🔍 检查当前状态...")
    port_occupied = check_port_3000()
    api_working = test_http_api()
    
    if port_occupied and api_working:
        print("✅ 插件已经激活，无需重新激活")
        return
    
    # 激活插件
    if open_project_and_activate_plugin(project_path, ets_file):
        # 验证激活结果
        print("\n🔍 验证激活结果...")
        if test_http_api():
            print("🎉 插件激活成功！现在可以调用HTTP API了")
        else:
            print("❌ 插件激活失败，请检查VSCode和插件状态")
    else:
        print("❌ 插件激活失败")
        print("\n💡 建议:")
        print("1. 手动打开VSCode")
        print("2. 打开ArkTS项目文件夹")
        print("3. 打开一个.ets文件")
        print("4. 等待插件激活")

if __name__ == '__main__':
    main() 