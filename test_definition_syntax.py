#!/usr/bin/env python3
"""
测试ArkTS各种语法元素的定义查找
"""

import requests
import json
import os
import sys

def test_definition_lookup(file_path, test_cases):
    """
    测试定义查找
    
    Args:
        file_path: 要测试的文件路径
        test_cases: 测试用例列表，每个包含描述、行号、字符位置
    """
    print(f"🔍 测试文件: {file_path}")
    print("=" * 60)
    
    success_count = 0
    total_count = len(test_cases)
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n📋 测试 {i}/{total_count}: {test_case['description']}")
        print(f"   位置: 第{test_case['line']}行, 第{test_case['character']}列")
        
        # 查找定义
        success, locations, error = find_definition(
            file_path, 
            test_case['line'], 
            test_case['character']
        )
        
        if success:
            if locations:
                print(f"   ✅ 找到 {len(locations)} 个定义")
                for j, location in enumerate(locations, 1):
                    print(f"      {j}. {location}")
            else:
                print("   ⚠️  未找到定义")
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

def find_definition(file_path, line, character):
    """
    查找定义
    
    Returns:
        (success, locations, error_message)
    """
    try:
        response = requests.post(
            'http://localhost:3000/find-definition',
            json={
                'filePath': file_path,
                'line': line - 1,  # 转换为0-based
                'character': character - 1
            },
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            if data.get('success'):
                locations = data.get('locations', [])
                # 格式化位置信息
                formatted_locations = []
                for loc in locations:
                    uri = loc.get('uri', '')
                    range_info = loc.get('range', {})
                    
                    # 处理URI格式
                    if isinstance(uri, dict):
                        file_path = uri.get('path', '')
                    else:
                        file_path = uri.replace('file://', '')
                    
                    # 处理range格式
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
                    
                    location_str = f"{file_name}:{start.get('line', 0) + 1}:{start.get('character', 0) + 1}"
                    formatted_locations.append(location_str)
                
                return True, formatted_locations, None
            else:
                return False, [], data.get('error', 'Unknown error')
        else:
            return False, [], f'HTTP {response.status_code}: {response.text}'
            
    except requests.exceptions.ConnectionError:
        return False, [], 'Connection refused - 请确保服务器正在运行'
    except requests.exceptions.Timeout:
        return False, [], 'Request timeout - 服务器响应超时'
    except Exception as e:
        return False, [], f'Unexpected error: {str(e)}'

def create_test_file():
    """创建一个包含各种语法元素的测试文件"""
    test_content = '''@Entry
@Component
struct TestComponent {
  @State message: string = "Hello ArkTS"
  @Prop title: string
  @Link count: number
  
  private helper: string = "helper"
  
  aboutToAppear() {
    console.log("Component will appear")
  }
  
  build() {
    Column() {
      Text(this.message)
      Button(this.title) {
        this.handleClick()
      }
      Row() {
        Text("Count: " + this.count)
      }
    }
  }
  
  private handleClick() {
    this.message = "Clicked!"
  }
  
  static getInstance(): TestComponent {
    return new TestComponent()
  }
}

// 普通函数
function greet(name: string): string {
  return "Hello " + name
}

// 箭头函数
const sum = (a: number, b: number): number => a + b

// 类
class Calculator {
  add(a: number, b: number): number {
    return a + b
  }
  
  static multiply(x: number, y: number): number {
    return x * y
  }
}

// 接口
interface User {
  id: number
  name: string
}

// 类型别名
type Point = {
  x: number
  y: number
}

// 枚举
enum Status {
  Loading = "loading",
  Success = "success",
  Error = "error"
}

// 导入
import router from '@ohos.router'
import { Text, Button } from '@kit.ArkUI'

// 导出
export function helper() {
  return "helper function"
}

export class Utils {
  static format() {
    return "formatted"
  }
}
'''
    
    test_file_path = "test_definition_syntax.ets"
    with open(test_file_path, 'w', encoding='utf-8') as f:
        f.write(test_content)
    
    return test_file_path

def main():
    """主函数"""
    print("🚀 ArkTS 定义查找语法测试")
    print("=" * 50)
    
    # 检查服务器状态
    try:
        response = requests.post(
            'http://localhost:3000/find-definition',
            json={'filePath': 'test.ets', 'line': 0, 'character': 0},
            timeout=5
        )
        if response.status_code != 200:
            print("❌ 服务器连接异常")
            return
    except:
        print("❌ 无法连接到服务器")
        print("请确保VSCode已打开ArkTS项目且插件已激活")
        return
    
    print("✅ 服务器连接正常")
    print()
    
    # 创建测试文件
    test_file = create_test_file()
    test_file_abs = os.path.abspath(test_file)
    print(f"📄 创建测试文件: {test_file}")
    print(f"📄 绝对路径: {test_file_abs}")
    print()
    
    # 定义测试用例
    test_cases = [
        # 装饰器测试
        {'description': '测试 @Entry 装饰器', 'line': 1, 'character': 3},
        {'description': '测试 @Component 装饰器', 'line': 2, 'character': 3},
        {'description': '测试 @State 装饰器', 'line': 4, 'character': 3},
        {'description': '测试 @Prop 装饰器', 'line': 5, 'character': 3},
        {'description': '测试 @Link 装饰器', 'line': 6, 'character': 3},
        
        # 变量测试
        {'description': '测试 message 变量', 'line': 4, 'character': 11},
        {'description': '测试 title 变量', 'line': 5, 'character': 8},
        {'description': '测试 count 变量', 'line': 6, 'character': 8},
        {'description': '测试 helper 变量', 'line': 8, 'character': 11},
        
        # 方法测试
        {'description': '测试 aboutToAppear 方法', 'line': 10, 'character': 3},
        {'description': '测试 build 方法', 'line': 15, 'character': 3},
        {'description': '测试 handleClick 方法', 'line': 25, 'character': 3},
        {'description': '测试 getInstance 静态方法', 'line': 29, 'character': 3},
        
        # 组件测试
        {'description': '测试 Column 组件', 'line': 16, 'character': 5},
        {'description': '测试 Text 组件', 'line': 17, 'character': 7},
        {'description': '测试 Button 组件', 'line': 18, 'character': 7},
        {'description': '测试 Row 组件', 'line': 21, 'character': 7},
        
        # 函数测试
        {'description': '测试 greet 函数', 'line': 35, 'character': 10},
        {'description': '测试 sum 箭头函数', 'line': 40, 'character': 7},
        
        # 类测试
        {'description': '测试 Calculator 类', 'line': 43, 'character': 7},
        {'description': '测试 add 方法', 'line': 44, 'character': 7},
        {'description': '测试 multiply 静态方法', 'line': 49, 'character': 3},
        
        # 接口和类型测试
        {'description': '测试 User 接口', 'line': 56, 'character': 10},
        {'description': '测试 Point 类型', 'line': 62, 'character': 6},
        {'description': '测试 Status 枚举', 'line': 68, 'character': 7},
        
        # 导入导出测试
        {'description': '测试 router 导入', 'line': 75, 'character': 8},
        {'description': '测试 Text 导入', 'line': 76, 'character': 8},
        {'description': '测试 helper 导出函数', 'line': 79, 'character': 10},
        {'description': '测试 Utils 导出类', 'line': 83, 'character': 7},
    ]
    
    # 执行测试
    test_definition_lookup(test_file_abs, test_cases)
    
    # 清理测试文件
    try:
        os.remove(test_file)
        print(f"\n🧹 清理测试文件: {test_file}")
    except:
        pass
    
    print("\n💡 测试说明:")
    print("- 装饰器定义通常在系统库中")
    print("- 系统API定义在SDK中")
    print("- 自定义符号定义在当前项目或导入的模块中")
    print("- 某些符号可能没有定义信息（如字面量、表达式等）")

if __name__ == '__main__':
    main() 