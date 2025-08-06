# ArkTS LSP Python 客户端

这个Python脚本用于调用ArkTS语言服务器的定义查找API。

## 安装依赖

```bash
pip install requests
```

## 使用方法

### 1. 简化版本 (simple_arkts_client.py)

#### 命令行使用
```bash
python simple_arkts_client.py <文件路径> <行号> <字符位置>
```

#### 示例
```bash
python simple_arkts_client.py /Users/feiyu/Desktop/lsp/arkTS/sample/entry/src/main/ets/pages/Index.ets 10 8
```

### 2. 完整版本 (arkts_lsp_client.py)

#### 运行测试
```bash
python arkts_lsp_client.py
```

#### 交互模式
```bash
python arkts_lsp_client.py --interactive
```

## 功能特性

### ✅ 已实现功能
- **服务器状态检查**: 自动检查LSP服务器是否运行
- **定义查找**: 查找符号的定义位置
- **错误处理**: 完善的错误处理和提示
- **交互模式**: 支持交互式输入
- **批量测试**: 内置多个测试用例

### 🔄 计划功能
- **引用查找**: 查找符号的所有引用
- **符号搜索**: 搜索项目中的符号
- **代码补全**: 获取代码补全建议
- **语法检查**: 获取语法错误信息

## API 接口

### 定义查找
```python
from arkts_lsp_client import ArkTSLSPClient

client = ArkTSLSPClient()
success, locations, error = client.find_definition(
    file_path="/path/to/file.ets",
    line=10,        # 从1开始
    character=15     # 从1开始
)

if success:
    for location in locations:
        print(f"定义位置: {location.uri}")
        print(f"行: {location.line}, 列: {location.character}")
```

### 服务器状态检查
```python
if client.check_server_status():
    print("服务器正常运行")
else:
    print("服务器未运行")
```

## 输出示例

### 成功找到定义
```
🚀 ArkTS LSP 客户端
==============================
🔍 检查服务器状态...
✅ 服务器连接正常

📝 开始测试定义查找...

📋 测试 Hello 结构体
   文件: /Users/feiyu/Desktop/lsp/arkTS/sample/entry/src/main/ets/pages/Index.ets
   位置: 第10行, 第8列
   ✅ 找到 1 个定义:
      1. /Users/feiyu/Desktop/lsp/arkTS/sample/entry/src/main/ets/pages/Index.ets
         位置: 第10行, 第8列

🎉 测试完成！
```

### 未找到定义
```
📋 测试 @Entry 装饰器
   文件: /Users/feiyu/Desktop/lsp/arkTS/sample/entry/src/main/ets/pages/Index.ets
   位置: 第1行, 第3列
   ⚠️  未找到定义
```

### 服务器错误
```
❌ 无法连接到 ArkTS LSP 服务器
请确保:
1. VSCode 已打开 ArkTS 项目
2. ArkTS Support 扩展已激活
3. 服务器在端口 3000 上运行
```

## 故障排除

### 1. 连接失败
- 确保VSCode已打开ArkTS项目
- 确保ArkTS Support扩展已激活
- 检查端口3000是否被占用

### 2. 找不到定义
- 确保文件路径正确
- 确保行号和字符位置正确
- 某些符号（如装饰器）可能没有可跳转的定义

### 3. 权限错误
- 确保有读取文件的权限
- 确保文件路径是绝对路径

## 扩展开发

### 添加新的API调用
```python
def find_references(self, file_path: str, line: int, character: int):
    """查找引用"""
    # 实现引用查找逻辑
    pass
```

### 自定义输出格式
```python
def print_definition_locations(locations: List[DefinitionLocation]):
    """自定义输出格式"""
    for location in locations:
        print(f"📍 {location.uri}:{location.line}:{location.character}")
```

## 许可证

MIT License 