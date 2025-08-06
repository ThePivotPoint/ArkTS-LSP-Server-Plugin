#!/usr/bin/env python3
"""
简化版 ArkTS LSP 客户端
支持查找定义、引用和签名帮助
"""

import requests
import json
import sys
import os


def find_definition(file_path: str, line: int, character: int):
    """
    查找定义
    
    Args:
        file_path: 文件路径
        line: 行号（从1开始）
        character: 字符位置（从1开始）
    """
    url = 'http://localhost:3000/find-definition'
    
    # 转换为LSP格式（从0开始）
    payload = {
        'filePath': file_path,
        'line': line - 1,
        'character': character - 1
    }
    
    try:
        response = requests.post(url, json=payload, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            if data.get('success'):
                locations = data.get('locations', [])
                if locations:
                    print(f"✅ 找到 {len(locations)} 个定义:")
                    for i, location in enumerate(locations, 1):
                        uri = location.get('targetUri', '')
                        range_info = location.get('targetRange', {})
                        
                        # 处理URI格式
                        if isinstance(uri, dict):
                            file_path = uri.get('path', '')
                        else:
                            file_path = uri.replace('file://', '')
                        
                        # 处理range格式 - 根据实际数据格式修正
                        if isinstance(range_info, list):
                            if len(range_info) >= 2:
                                start = range_info[0]
                                end = range_info[1]
                            else:
                                start = end = {}
                        else:
                            start = range_info.get('start', {})
                            end = range_info.get('end', {})
                        
                        # 提取文件名
                        file_name = file_path.split('/')[-1] if '/' in file_path else file_path
                        
                        print(f"   {i}. 文件: {file_name}")
                        print(f"      路径: {file_path}")
                        print(f"      位置: 第{start.get('line', 0) + 1}行, 第{start.get('character', 0) + 1}列")
                        if end.get('line', 0) != start.get('line', 0) or end.get('character', 0) != start.get('character', 0):
                            print(f"      范围: 第{start.get('line', 0) + 1}行第{start.get('character', 0) + 1}列 - 第{end.get('line', 0) + 1}行第{end.get('character', 0) + 1}列")
                        print()
                else:
                    print("⚠️  未找到定义")
            else:
                print(f"❌ 错误: {data.get('error', 'Unknown error')}")
        else:
            print(f"❌ HTTP错误: {response.status_code}")
            
    except requests.exceptions.RequestException as e:
        print(f"❌ 网络错误: {e}")
    except json.JSONDecodeError as e:
        print(f"❌ JSON解析错误: {e}")


def find_references(file_path: str, line: int, character: int):
    """
    查找引用
    
    Args:
        file_path: 文件路径
        line: 行号（从1开始）
        character: 字符位置（从1开始）
    """
    url = 'http://localhost:3000/find-references'
    
    # 转换为LSP格式（从0开始）
    payload = {
        'filePath': file_path,
        'line': line - 1,
        'character': character - 1
    }
    
    try:
        response = requests.post(url, json=payload, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            if data.get('success'):
                locations = data.get('locations', [])
                if locations:
                    print(f"✅ 找到 {len(locations)} 个引用:")
                    for i, location in enumerate(locations, 1):
                        uri = location.get('uri', '')
                        range_info = location.get('range', {})
                        
                        # 处理URI格式
                        if isinstance(uri, dict):
                            file_path = uri.get('path', '')
                        else:
                            file_path = uri.replace('file://', '')
                        
                        # 处理range格式 - 根据实际数据格式修正
                        if isinstance(range_info, list):
                            if len(range_info) >= 2:
                                start = range_info[0]
                                end = range_info[1]
                            else:
                                start = end = {}
                        else:
                            start = range_info.get('start', {})
                            end = range_info.get('end', {})
                        
                        # 提取文件名
                        file_name = file_path.split('/')[-1] if '/' in file_path else file_path
                        
                        print(f"   {i}. 文件: {file_name}")
                        print(f"      路径: {file_path}")
                        print(f"      位置: 第{start.get('line', 0) + 1}行, 第{start.get('character', 0) + 1}列")
                        if end.get('line', 0) != start.get('line', 0) or end.get('character', 0) != start.get('character', 0):
                            print(f"      范围: 第{start.get('line', 0) + 1}行第{start.get('character', 0) + 1}列 - 第{end.get('line', 0) + 1}行第{end.get('character', 0) + 1}列")
                        print()
                else:
                    print("⚠️  未找到引用")
                    print("💡 可能的原因:")
                    print("   - 该符号没有其他引用")
                    print("   - 符号类型不支持引用查找")
                    print("   - 项目配置问题")
            else:
                print(f"❌ 错误: {data.get('error', 'Unknown error')}")
        else:
            print(f"❌ HTTP错误: {response.status_code}")
            
    except requests.exceptions.RequestException as e:
        print(f"❌ 网络错误: {e}")
    except json.JSONDecodeError as e:
        print(f"❌ JSON解析错误: {e}")


def get_signature_help(file_path: str, line: int, character: int):
    """
    获取签名帮助
    
    Args:
        file_path: 文件路径
        line: 行号（从1开始）
        character: 字符位置（从1开始）
    """
    url = 'http://localhost:3000/signature-help'
    
    # 转换为LSP格式（从0开始）
    payload = {
        'filePath': file_path,
        'line': line - 1,
        'character': character - 1
    }
    
    try:
        response = requests.post(url, json=payload, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            if data.get('success'):
                signature_help = data.get('signatureHelp')
                if signature_help:
                    print("✅ 签名帮助信息:")
                    print(f"   活跃签名: {signature_help.get('activeSignature', 0)}")
                    print(f"   活跃参数: {signature_help.get('activeParameter', 0)}")
                    
                    signatures = signature_help.get("signatures", [])
                    for i, sig in enumerate(signatures):
                        print(f"   签名 {i + 1}: {sig.get('label', 'Unknown')}")
                        if sig.get("documentation"):
                            print(f"     文档: {sig.get('documentation')}")
                        
                        parameters = sig.get("parameters", [])
                        for j, param in enumerate(parameters):
                            print(f"     参数 {j + 1}: {param.get('label', 'Unknown')}")
                            if param.get("documentation"):
                                print(f"       文档: {param.get('documentation')}")
                else:
                    print("⚠️  未找到签名帮助")
            else:
                print(f"❌ 错误: {data.get('error', 'Unknown error')}")
        else:
            print(f"❌ HTTP错误: {response.status_code}")
            
    except requests.exceptions.RequestException as e:
        print(f"❌ 网络错误: {e}")
    except json.JSONDecodeError as e:
        print(f"❌ JSON解析错误: {e}")


def check_server():
    """检查服务器状态"""
    try:
        response = requests.post(
            'http://localhost:3000/find-definition',
            json={'filePath': '', 'line': 0, 'character': 0},
            timeout=5
        )
        return response.status_code == 200
    except:
        return False


def main():
    """主函数 - 调用三个核心方法"""
    print("🚀 ArkTS LSP 客户端")
    print("=" * 30)
    
    # 检查服务器
    if not check_server():
        print("❌ 无法连接到服务器")
        print("请确保VSCode已打开ArkTS项目且扩展已激活")
        return
    
    print("✅ 服务器连接正常")
    print()
    
    # 测试文件路径和位置
    file_path = "/Users/feiyu/Desktop/arkts-projects/applications_app_samples/code/BasicFeature/Connectivity/Bluetooth/entry/src/ohosTest/ets/test/Index.test.ets"
    line = 62
    character = 75
    
    print(f"📁 测试文件: {file_path}")
    print(f"📍 测试位置: 第{line}行, 第{character}列")
    print()
    
    # 调用三个核心方法
    print("🔍 1. 查找定义:")
    find_definition(file_path, line, character)
    
    print("🔍 2. 查找引用:")
    find_references(file_path, line, character)
    
    print("🔍 3. 获取签名帮助:")
    get_signature_help(file_path, line, character)
    
    print("✅ 测试完成")


if __name__ == '__main__':
    main() 