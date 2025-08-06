#!/usr/bin/env python3
"""
Windows环境下ArkTS插件激活问题诊断和修复
"""

import subprocess
import json
import os
import sys
import requests

def check_extension_activation():
    """检查插件激活状态"""
    print("🔍 检查插件激活状态...")
    
    # 检查插件是否已安装
    try:
        result = subprocess.run(['code', '--list-extensions'], 
                              capture_output=True, text=True, timeout=10)
        if result.returncode == 0:
            extensions = result.stdout.strip().split('\n')
            naily_extensions = [ext for ext in extensions if 'naily' in ext.lower()]
            if naily_extensions:
                print("   ✅ 插件已安装:")
                for ext in naily_extensions:
                    print(f"      - {ext}")
            else:
                print("   ❌ 未找到Naily插件")
                return False
        else:
            print("   ❌ 无法获取插件列表")
            return False
    except Exception as e:
        print(f"   ❌ 检查插件时出错: {e}")
        return False
    
    # 检查HTTP API是否可用
    print("\n🔍 检查HTTP API...")
    try:
        response = requests.post(
            'http://localhost:3000/find-definition',
            json={'filePath': 'test.ets', 'line': 0, 'character': 0},
            timeout=5
        )
        if response.status_code == 200:
            print("   ✅ HTTP API可用")
            return True
        else:
            print(f"   ❌ HTTP API响应异常: {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print("   ❌ HTTP API不可用 (Connection refused)")
        return False
    except Exception as e:
        print(f"   ❌ 测试HTTP API时出错: {e}")
        return False

def check_vscode_workspace():
    """检查VSCode工作区设置"""
    print("\n🔍 检查VSCode工作区...")
    
    # 检查是否有ArkTS项目
    current_dir = os.getcwd()
    ets_files = []
    
    for root, dirs, files in os.walk(current_dir):
        for file in files:
            if file.endswith('.ets'):
                ets_files.append(os.path.join(root, file))
                if len(ets_files) >= 5:  # 只显示前5个
                    break
        if len(ets_files) >= 5:
            break
    
    if ets_files:
        print("   ✅ 找到.ets文件:")
        for file in ets_files[:3]:
            print(f"      - {file}")
        if len(ets_files) > 3:
            print(f"      - ... 还有 {len(ets_files) - 3} 个文件")
    else:
        print("   ⚠️  未找到.ets文件")
        print("   💡 建议: 打开一个包含.ets文件的ArkTS项目")
    
    return len(ets_files) > 0

def check_extension_configuration():
    """检查插件配置"""
    print("\n🔍 检查插件配置...")
    
    # 检查VSCode设置
    try:
        # 尝试获取VSCode设置目录
        if sys.platform == "win32":
            settings_dir = os.path.expanduser("~/AppData/Roaming/Code/User")
        else:
            settings_dir = os.path.expanduser("~/.config/Code/User")
        
        settings_file = os.path.join(settings_dir, "settings.json")
        if os.path.exists(settings_file):
            print(f"   ✅ VSCode设置文件存在: {settings_file}")
            try:
                with open(settings_file, 'r', encoding='utf-8') as f:
                    settings = json.load(f)
                print("   ✅ 设置文件可读")
            except Exception as e:
                print(f"   ❌ 设置文件读取失败: {e}")
        else:
            print(f"   ⚠️  VSCode设置文件不存在: {settings_file}")
    except Exception as e:
        print(f"   ❌ 检查设置时出错: {e}")

def provide_activation_steps():
    """提供激活步骤"""
    print("\n📋 插件激活步骤:")
    print("=" * 50)
    print("1. 确保VSCode完全关闭")
    print("2. 以管理员身份重新打开VSCode")
    print("3. 打开一个ArkTS项目文件夹（不是单个文件）")
    print("4. 在项目中打开一个.ets文件")
    print("5. 等待几秒钟让插件加载")
    print("6. 检查'正在运行的扩展'")
    print()
    print("💡 如果仍然不显示，尝试:")
    print("- 按 Ctrl+Shift+P，输入 'Developer: Reload Window'")
    print("- 按 Ctrl+Shift+P，输入 'Developer: Show Running Extensions'")
    print("- 查看VSCode的输出面板中的插件日志")

def check_extension_logs():
    """检查插件日志"""
    print("\n🔍 检查插件日志...")
    print("请按以下步骤查看日志:")
    print("1. 在VSCode中按 Ctrl+Shift+P")
    print("2. 输入 'Developer: Show Logs'")
    print("3. 选择 'Extension Host'")
    print("4. 查看是否有Naily插件的错误信息")
    print()
    print("或者:")
    print("1. 按 Ctrl+Shift+P")
    print("2. 输入 'Developer: Show Running Extensions'")
    print("3. 查看插件状态")

def force_extension_reload():
    """强制重新加载插件"""
    print("\n🔧 强制重新加载插件...")
    print("请按以下步骤操作:")
    print("1. 在VSCode中按 Ctrl+Shift+P")
    print("2. 输入 'Developer: Reload Window'")
    print("3. 等待VSCode重新加载")
    print("4. 打开ArkTS项目和.ets文件")
    print("5. 再次检查'正在运行的扩展'")

def main():
    """主函数"""
    print("🚀 Windows环境下ArkTS插件激活诊断")
    print("=" * 60)
    print()
    
    # 检查各项状态
    api_available = check_extension_activation()
    has_ets_files = check_vscode_workspace()
    check_extension_configuration()
    
    print("\n📊 诊断结果:")
    print(f"   HTTP API可用: {'✅' if api_available else '❌'}")
    print(f"   找到.ets文件: {'✅' if has_ets_files else '❌'}")
    
    if api_available:
        print("\n🎉 插件已正确激活！")
        print("HTTP API可用，说明插件正在运行")
    else:
        print("\n⚠️  插件未激活")
        provide_activation_steps()
        check_extension_logs()
        force_extension_reload()
    
    print("\n💡 额外建议:")
    print("- 确保打开的是项目文件夹，不是单个文件")
    print("- 检查VSCode版本是否与插件兼容")
    print("- 尝试禁用其他可能冲突的插件")
    print("- 检查Windows防火墙是否阻止了端口3000")

if __name__ == '__main__':
    main() 