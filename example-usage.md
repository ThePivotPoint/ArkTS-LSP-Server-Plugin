# ArkTS 定义查找 API 使用示例

## 功能概述

这个工程已经扩展了现有的 ArkTS VSCode 扩展，添加了一个 HTTP API 服务器，允许你通过 HTTP 请求来查找 ArkTS 代码中的定义位置。

## 使用方法

### 1. 启动 VSCode 扩展

当你打开一个 ArkTS 项目时，扩展会自动启动，并在端口 3000 上启动 HTTP API 服务器。

### 2. 发送 HTTP 请求

#### 查找定义

```bash
curl -X POST http://localhost:3000/find-definition \
  -H "Content-Type: application/json" \
  -d '{
    "filePath": "/path/to/your/file.ets",
    "line": 10,
    "character": 15
  }'
```

#### 请求参数

- `filePath`: 文件的绝对路径
- `line`: 行号（从0开始）
- `character`: 字符位置（从0开始）

#### 响应格式

```json
{
  "success": true,
  "locations": [
    {
      "uri": "file:///path/to/definition/file.ets",
      "range": {
        "start": {
          "line": 5,
          "character": 10
        },
        "end": {
          "line": 5,
          "character": 20
        }
      }
    }
  ]
}
```

### 3. JavaScript/TypeScript 客户端示例

```javascript
async function findDefinition(filePath, line, character) {
  const response = await fetch('http://localhost:3000/find-definition', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      filePath,
      line,
      character
    })
  });
  
  return await response.json();
}

// 使用示例
findDefinition('/Users/feiyu/Desktop/project/src/main.ets', 10, 15)
  .then(result => {
    if (result.success) {
      console.log('找到定义位置:', result.locations);
    } else {
      console.error('查找失败:', result.error);
    }
  });
```

### 4. Python 客户端示例

```python
import requests
import json

def find_definition(file_path, line, character):
    url = 'http://localhost:3000/find-definition'
    data = {
        'filePath': file_path,
        'line': line,
        'character': character
    }
    
    response = requests.post(url, json=data)
    return response.json()

# 使用示例
result = find_definition('/Users/feiyu/Desktop/project/src/main.ets', 10, 15)
if result['success']:
    print('找到定义位置:', result['locations'])
else:
    print('查找失败:', result['error'])
```

## 支持的查找类型

1. **函数定义**: 查找函数、方法的定义位置
2. **变量定义**: 查找变量、常量的定义位置
3. **类型定义**: 查找接口、类的定义位置
4. **导入定义**: 查找导入模块的定义位置
5. **ArkTS API**: 查找 ArkTS 官方 API 的定义位置

## 错误处理

如果查找失败，响应会包含错误信息：

```json
{
  "success": false,
  "error": "找不到定义"
}
```

## 注意事项

1. 确保 VSCode 扩展已经正确安装并激活
2. 确保项目中有正确的 `tsconfig.json` 配置
3. 文件路径必须是绝对路径
4. 行号和字符位置都是从0开始计数
5. 服务器默认运行在端口 3000，可以在扩展配置中修改

## 扩展配置

你可以在 VSCode 设置中配置 API 服务器的端口：

```json
{
  "ets.definitionApiPort": 3000
}
```

## 调试

如果遇到问题，可以查看 VSCode 的输出面板中的 "ArkTS Support" 日志来获取更多信息。 