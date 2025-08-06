#!/usr/bin/env python3
"""
ArkTS 引用查找测试脚本
专门测试引用查找功能
"""

import sys
import os
from arkts_lsp_client import ArkTSLSPClient, print_references

def test_references():
    """测试引用查找功能"""
    print("🔍 ArkTS 引用查找测试")
    print("=" * 50)
    
    # 创建客户端
    client = ArkTSLSPClient()
    
    # 检查服务器状态
    print("🔍 检查服务器状态...")
    if not client.check_server_status():
        print("❌ 无法连接到 ArkTS LSP 服务器")
        print("请确保:")
        print("1. VSCode 已打开 ArkTS 项目")
        print("2. ArkTS Support 扩展已激活")
        print("3. 服务器在端口 3000 上运行")
        return False
    
    print("✅ 服务器连接正常")
    print()
    
    # 测试用例 - 针对引用查找优化
    test_cases = [
        {
            'name': '测试 message 变量定义',
            'file': '/Users/feiyu/Desktop/lsp/arkTS/sample/entry/src/main/ets/pages/Index.ets',
            'line': 5,
            'character': 10,
            'description': '查找 message 变量的定义位置'
        },
        {
            'name': '测试 message 变量引用',
            'file': '/Users/feiyu/Desktop/lsp/arkTS/sample/entry/src/main/ets/pages/Index.ets',
            'line': 5,
            'character': 10,
            'description': '查找 message 变量的所有引用'
        },
        {
            'name': '测试 Hello 结构体定义',
            'file': '/Users/feiyu/Desktop/lsp/arkTS/sample/entry/src/main/ets/pages/Index.ets',
            'line': 15,
            'character': 10,
            'description': '查找 Hello 结构体的定义位置'
        },
        {
            'name': '测试 Hello 结构体引用',
            'file': '/Users/feiyu/Desktop/lsp/arkTS/sample/entry/src/main/ets/pages/Index.ets',
            'line': 15,
            'character': 10,
            'description': '查找 Hello 结构体的所有引用'
        },
        {
            'name': '测试 hello 方法定义',
            'file': '/Users/feiyu/Desktop/lsp/arkTS/sample/entry/src/main/ets/pages/Index.ets',
            'line': 20,
            'character': 3,
            'description': '查找 hello 方法的定义位置'
        },
        {
            'name': '测试 hello 方法引用',
            'file': '/Users/feiyu/Desktop/lsp/arkTS/sample/entry/src/main/ets/pages/Index.ets',
            'line': 20,
            'character': 3,
            'description': '查找 hello 方法的所有引用'
        },
        {
            'name': '测试 world 方法定义',
            'file': '/Users/feiyu/Desktop/lsp/arkTS/sample/entry/src/main/ets/pages/Index.ets',
            'line': 7,
            'character': 3,
            'description': '查找 world 方法的定义位置'
        },
        {
            'name': '测试 world 方法引用',
            'file': '/Users/feiyu/Desktop/lsp/arkTS/sample/entry/src/main/ets/pages/Index.ets',
            'line': 7,
            'character': 3,
            'description': '查找 world 方法的所有引用'
        }
    ]
    
    print("📝 开始测试引用查找...")
    print()
    
    success_count = 0
    total_count = len(test_cases)
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"📋 测试 {i}/{total_count}: {test_case['name']}")
        print(f"   描述: {test_case['description']}")
        print(f"   文件: {test_case['file']}")
        print(f"   位置: 第{test_case['line']}行, 第{test_case['character']}列")
        
        # 检查文件是否存在
        if not os.path.exists(test_case['file']):
            print(f"   ❌ 文件不存在: {test_case['file']}")
            print()
            continue
        
        # 查找引用
        success, locations, error = client.find_references(
            test_case['file'],
            test_case['line'],
            test_case['character']
        )
        
        if success:
            print_references(locations)
            success_count += 1
        else:
            print(f"   ❌ 请求失败: {error}")
        
        print()
    
    # 打印测试结果
    print("📊 测试结果总结")
    print("=" * 30)
    print(f"✅ 成功: {success_count}/{total_count}")
    print(f"❌ 失败: {total_count - success_count}/{total_count}")
    print(f"📈 成功率: {success_count/total_count*100:.1f}%")
    
    return success_count > 0

def interactive_reference_test():
    """交互式引用查找测试"""
    print("🔍 ArkTS 引用查找 - 交互模式")
    print("=" * 50)
    
    client = ArkTSLSPClient()
    
    if not client.check_server_status():
        print("❌ 无法连接到服务器")
        return
    
    print("✅ 服务器连接正常")
    print("输入 'quit' 退出")
    print()
    
    while True:
        try:
            # 获取用户输入
            file_path = input("📁 文件路径: ").strip()
            if file_path.lower() == 'quit':
                break
            
            if not os.path.exists(file_path):
                print("❌ 文件不存在")
                continue
            
            line = int(input("📄 行号: "))
            character = int(input("📍 字符位置: "))
            
            print(f"\n🔍 查找引用...")
            print(f"   文件: {file_path}")
            print(f"   位置: 第{line}行, 第{character}列")
            
            success, locations, error = client.find_references(file_path, line, character)
            
            if success:
                print_references(locations)
            else:
                print(f"❌ 错误: {error}")
            
            print()
            
        except KeyboardInterrupt:
            print("\n👋 再见！")
            break
        except ValueError:
            print("❌ 请输入有效的数字")
        except Exception as e:
            print(f"❌ 错误: {e}")

def main():
    """主函数"""
    if len(sys.argv) > 1:
        if sys.argv[1] == '--interactive':
            interactive_reference_test()
        else:
            print("用法: python test_references.py [--interactive]")
    else:
        test_references()

if __name__ == '__main__':
    main() 