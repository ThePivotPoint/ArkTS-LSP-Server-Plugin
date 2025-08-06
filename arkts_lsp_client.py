#!/usr/bin/env python3
"""
ArkTS LSP 客户端
用于调用 ArkTS 语言服务器的定义查找 API
"""

import requests
import json
import sys
import os
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass


@dataclass
class DefinitionLocation:
    """定义位置信息"""
    uri: str
    line: int
    character: int
    end_line: int
    end_character: int
    
    @classmethod
    def from_lsp_location(cls, location: Dict) -> 'DefinitionLocation':
        """从LSP位置对象创建DefinitionLocation"""
        # 处理URI格式
        uri_obj = location.get('uri', '')
        if isinstance(uri_obj, dict):
            # VSCode URI格式: {'$mid': 1, 'path': '/path/to/file', 'scheme': 'file'}
            uri = uri_obj.get('path', '')
        elif isinstance(uri_obj, str):
            # 字符串URI格式: 'file:///path/to/file'
            uri = uri_obj.replace('file://', '')
        else:
            uri = str(uri_obj)
        
        # 处理range格式
        range_obj = location.get('range', {})
        if isinstance(range_obj, list):
            # 数组格式: [start, end]
            if len(range_obj) >= 2:
                start = range_obj[0]
                end = range_obj[1]
            else:
                start = end = {}
        else:
            # 对象格式: {start: {...}, end: {...}}
            start = range_obj.get('start', {})
            end = range_obj.get('end', {})
        
        return cls(
            uri=uri,
            line=start.get('line', 0) + 1,  # LSP从0开始，显示时从1开始
            character=start.get('character', 0) + 1,
            end_line=end.get('line', 0) + 1,
            end_character=end.get('character', 0) + 1
        )


@dataclass
class SignatureHelp:
    """签名帮助信息"""
    label: str
    documentation: Optional[str]
    parameters: List[str]
    active_parameter: int
    
    @classmethod
    def from_lsp_signature_help(cls, signature_help: Dict) -> 'SignatureHelp':
        """从LSP签名帮助对象创建SignatureHelp"""
        signatures = signature_help.get('signatures', [])
        if not signatures:
            return cls("", None, [], 0)
        
        signature = signatures[0]  # 取第一个签名
        parameters = []
        for param in signature.get('parameters', []):
            parameters.append(param.get('label', ''))
        
        return cls(
            label=signature.get('label', ''),
            documentation=signature.get('documentation', {}).get('value', ''),
            parameters=parameters,
            active_parameter=signature_help.get('activeParameter', 0)
        )


class ArkTSLSPClient:
    """ArkTS LSP 客户端"""
    
    def __init__(self, host: str = 'localhost', port: int = 3000):
        self.base_url = f'http://{host}:{port}'
        self.session = requests.Session()
        self.session.headers.update({
            'Content-Type': 'application/json',
            'User-Agent': 'ArkTS-LSP-Client/1.0'
        })
    
    def check_server_status(self) -> bool:
        """检查服务器状态"""
        try:
            response = self.session.post(
                f'{self.base_url}/find-definition',
                json={'filePath': '', 'line': 0, 'character': 0},
                timeout=5
            )
            return response.status_code == 200
        except requests.exceptions.RequestException:
            return False
    
    def find_definition(self, file_path: str, line: int, character: int) -> Tuple[bool, List[DefinitionLocation], Optional[str]]:
        """
        查找定义
        
        Args:
            file_path: 文件路径
            line: 行号（从1开始）
            character: 字符位置（从1开始）
            
        Returns:
            (success, locations, error_message)
        """
        try:
            # 转换为LSP格式（从0开始）
            lsp_line = line - 1
            lsp_character = character - 1
            
            payload = {
                'filePath': file_path,
                'line': lsp_line,
                'character': lsp_character
            }
            
            response = self.session.post(
                f'{self.base_url}/find-definition',
                json=payload,
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                if data.get('success'):
                    locations = []
                    for loc in data.get('locations', []):
                        locations.append(DefinitionLocation.from_lsp_location(loc))
                    return True, locations, None
                else:
                    return False, [], data.get('error', 'Unknown error')
            else:
                return False, [], f'HTTP {response.status_code}: {response.text}'
                
        except requests.exceptions.RequestException as e:
            return False, [], f'Network error: {str(e)}'
        except json.JSONDecodeError as e:
            return False, [], f'Invalid JSON response: {str(e)}'
        except Exception as e:
            return False, [], f'Unexpected error: {str(e)}'
    
    def find_references(self, file_path: str, line: int, character: int) -> Tuple[bool, List[DefinitionLocation], Optional[str]]:
        """
        查找引用
        
        Args:
            file_path: 文件路径
            line: 行号（从1开始）
            character: 字符位置（从1开始）
            
        Returns:
            (success, locations, error_message)
        """
        try:
            # 验证文件是否存在
            if not os.path.exists(file_path):
                return False, [], f'File not found: {file_path}'
            
            # 转换为LSP格式（从0开始）
            lsp_line = line - 1
            lsp_character = character - 1
            
            payload = {
                'filePath': file_path,
                'line': lsp_line,
                'character': lsp_character
            }
            
            # 发送请求
            response = self.session.post(
                f'{self.base_url}/find-references',
                json=payload,
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                if data.get('success'):
                    locations = []
                    for loc in data.get('locations', []):
                        try:
                            locations.append(DefinitionLocation.from_lsp_location(loc))
                        except Exception as e:
                            # 如果解析某个位置失败，记录错误但继续处理其他位置
                            print(f"Warning: Failed to parse location {loc}: {e}")
                    return True, locations, None
                else:
                    error_msg = data.get('error', 'Unknown error')
                    return False, [], f'LSP error: {error_msg}'
            else:
                return False, [], f'HTTP {response.status_code}: {response.text}'
                
        except requests.exceptions.ConnectionError:
            return False, [], 'Connection refused - 请确保服务器正在运行'
        except requests.exceptions.Timeout:
            return False, [], 'Request timeout - 服务器响应超时'
        except requests.exceptions.RequestException as e:
            return False, [], f'Network error: {str(e)}'
        except json.JSONDecodeError as e:
            return False, [], f'Invalid JSON response: {str(e)}'
        except Exception as e:
            return False, [], f'Unexpected error: {str(e)}'
    
    def get_signature_help(self, file_path: str, line: int, character: int) -> Tuple[bool, Optional[SignatureHelp], Optional[str]]:
        """
        获取签名帮助
        
        Args:
            file_path: 文件路径
            line: 行号（从1开始）
            character: 字符位置（从1开始）
            
        Returns:
            (success, signature_help, error_message)
        """
        try:
            # 转换为LSP格式（从0开始）
            lsp_line = line - 1
            lsp_character = character - 1
            
            payload = {
                'filePath': file_path,
                'line': lsp_line,
                'character': lsp_character
            }
            
            response = self.session.post(
                f'{self.base_url}/signature-help',
                json=payload,
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                if data.get('success'):
                    signature_help_data = data.get('signatureHelp')
                    if signature_help_data:
                        signature_help = SignatureHelp.from_lsp_signature_help(signature_help_data)
                        return True, signature_help, None
                    else:
                        return True, None, None
                else:
                    return False, None, data.get('error', 'Unknown error')
            else:
                return False, None, f'HTTP {response.status_code}: {response.text}'
                
        except requests.exceptions.RequestException as e:
            return False, None, f'Network error: {str(e)}'
        except json.JSONDecodeError as e:
            return False, None, f'Invalid JSON response: {str(e)}'
        except Exception as e:
            return False, None, f'Unexpected error: {str(e)}'


def print_definition_locations(locations: List[DefinitionLocation]):
    """打印定义位置"""
    if not locations:
        print("   ⚠️  未找到定义")
        return
    
    print(f"   ✅ 找到 {len(locations)} 个定义:")
    for i, location in enumerate(locations, 1):
        print(f"      {i}. {location.uri}")
        print(f"         位置: 第{location.line}行, 第{location.character}列")
        if location.end_line != location.line or location.end_character != location.character:
            print(f"         范围: 第{location.line}行第{location.character}列 - 第{location.end_line}行第{location.end_character}列")


def print_references(locations: List[DefinitionLocation]):
    """打印引用位置"""
    if not locations:
        print("   ⚠️  未找到引用")
        print("   💡 可能的原因:")
        print("      - 该符号没有其他引用")
        print("      - 符号类型不支持引用查找")
        print("      - 项目配置问题")
        return
    
    print(f"   ✅ 找到 {len(locations)} 个引用:")
    for i, location in enumerate(locations, 1):
        # 提取文件名
        file_name = location.uri.split('/')[-1] if '/' in location.uri else location.uri
        
        print(f"      {i}. 文件: {file_name}")
        print(f"         完整路径: {location.uri}")
        print(f"         位置: 第{location.line}行, 第{location.character}列")
        
        # 如果有范围信息，显示范围
        if location.end_line != location.line or location.end_character != location.character:
            print(f"         范围: 第{location.line}行第{location.character}列 - 第{location.end_line}行第{location.end_character}列")
        
        print()


def print_signature_help(signature_help: SignatureHelp):
    """打印签名帮助信息"""
    if not signature_help:
        print("   ⚠️  未找到签名帮助")
        return
    
    print(f"   ✅ 签名帮助:")
    print(f"      函数: {signature_help.label}")
    if signature_help.documentation:
        print(f"      文档: {signature_help.documentation}")
    if signature_help.parameters:
        print(f"      参数:")
        for i, param in enumerate(signature_help.parameters):
            marker = " → " if i == signature_help.active_parameter else "   "
            print(f"        {marker}{param}")
    print(f"      当前参数: {signature_help.active_parameter + 1}")


def main():
    """主函数"""
    print("🚀 ArkTS LSP 客户端")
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
        sys.exit(1)
    
    print("✅ 服务器连接正常")
    print()
    
    # 测试用例
    test_cases = [
        {
            'name': '测试 @Entry 装饰器',
            'file': '/Users/feiyu/Desktop/lsp/arkTS/sample/entry/src/main/ets/pages/Index.ets',
            'line': 1,
            'character': 3
        },
        {
            'name': '测试 @Component 装饰器',
            'file': '/Users/feiyu/Desktop/lsp/arkTS/sample/entry/src/main/ets/pages/Index.ets',
            'line': 2,
            'character': 3
        },
        {
            'name': '测试 message 变量',
            'file': '/Users/feiyu/Desktop/lsp/arkTS/sample/entry/src/main/ets/pages/Index.ets',
            'line': 4,
            'character': 11
        },
        {
            'name': '测试 Hello 结构体',
            'file': '/Users/feiyu/Desktop/lsp/arkTS/sample/entry/src/main/ets/pages/Index.ets',
            'line': 10,
            'character': 8
        }
    ]
    
    print("📝 开始测试定义查找...")
    print()
    
    for test_case in test_cases:
        print(f"📋 {test_case['name']}")
        print(f"   文件: {test_case['file']}")
        print(f"   位置: 第{test_case['line']}行, 第{test_case['character']}列")
        
        success, locations, error = client.find_definition(
            test_case['file'],
            test_case['line'],
            test_case['character']
        )
        
        if success:
            print_definition_locations(locations)
        else:
            print(f"   ❌ 请求失败: {error}")
        
        print()
    
    print("📝 开始测试引用查找...")
    print()
    
    for test_case in test_cases:
        print(f"📋 {test_case['name']} - 查找引用")
        print(f"   文件: {test_case['file']}")
        print(f"   位置: 第{test_case['line']}行, 第{test_case['character']}列")
        
        success, locations, error = client.find_references(
            test_case['file'],
            test_case['line'],
            test_case['character']
        )
        
        if success:
            print_references(locations)
        else:
            print(f"   ❌ 请求失败: {error}")
        
        print()
    
    print("📝 开始测试签名帮助...")
    print()
    
    # 测试签名帮助
    signature_test_cases = [
        {
            'name': '测试函数调用',
            'file': '/Users/feiyu/Desktop/lsp/arkTS/sample/entry/src/main/ets/pages/Index.ets',
            'line': 5,
            'character': 15  # 在函数调用括号内
        }
    ]
    
    for test_case in signature_test_cases:
        print(f"📋 {test_case['name']}")
        print(f"   文件: {test_case['file']}")
        print(f"   位置: 第{test_case['line']}行, 第{test_case['character']}列")
        
        success, signature_help, error = client.get_signature_help(
            test_case['file'],
            test_case['line'],
            test_case['character']
        )
        
        if success:
            print_signature_help(signature_help)
        else:
            print(f"   ❌ 请求失败: {error}")
        
        print()
    
    print("🎉 测试完成！")


def interactive_mode():
    """交互模式"""
    print("🚀 ArkTS LSP 客户端 - 交互模式")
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
            file_path = input("📁 文件路径: ").strip()
            if file_path.lower() == 'quit':
                break
            
            if not os.path.exists(file_path):
                print("❌ 文件不存在")
                continue
            
            line = int(input("📄 行号: "))
            character = int(input("📍 字符位置: "))
            
            print("🔍 查找定义...")
            success, locations, error = client.find_definition(file_path, line, character)
            
            if success:
                print_definition_locations(locations)
            else:
                print(f"❌ 错误: {error}")
            
            print("🔍 查找引用...")
            success, locations, error = client.find_references(file_path, line, character)
            
            if success:
                print_references(locations)
            else:
                print(f"❌ 错误: {error}")
            
            print("🔍 获取签名帮助...")
            success, signature_help, error = client.get_signature_help(file_path, line, character)
            
            if success:
                print_signature_help(signature_help)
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


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == '--interactive':
        interactive_mode()
    else:
        main() 