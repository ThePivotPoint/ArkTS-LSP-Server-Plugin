# ArkTS插件激活问题分析

## 问题描述
- 插件已安装
- 手动打开.ets文件时，HTTP API (端口3000) 可以正常调用
- 通过代码命令打开项目时，HTTP API无法调用

## 原因分析

### 1. 插件激活条件
ArkTS插件需要满足以下条件才会激活：
- 打开的文件类型是 `.ets`
- 文件在ArkTS项目结构中
- VSCode识别到ArkTS语言环境

### 2. 代码命令打开 vs 手动打开的区别

**手动打开文件时：**
- VSCode会正确识别文件类型
- 插件会立即激活
- HTTP服务器会启动

**代码命令打开时：**
- 可能没有正确识别文件类型
- 插件可能没有激活
- HTTP服务器没有启动

## 解决方案

### 方案1: 确保文件类型识别
```python
import subprocess
import time

def open_arkts_project_with_activation():
    """打开ArkTS项目并确保插件激活"""
    
    # 1. 打开项目文件夹（不是单个文件）
    project_path = "/path/to/your/arkts/project"
    subprocess.run(['code', project_path])
    
    # 2. 等待VSCode启动
    time.sleep(3)
    
    # 3. 打开一个.ets文件
    ets_file = "/path/to/your/arkts/project/src/main/ets/pages/Index.ets"
    subprocess.run(['code', ets_file])
    
    # 4. 等待插件激活
    time.sleep(5)
    
    # 5. 测试HTTP API
    test_http_api()

def test_http_api():
    """测试HTTP API是否可用"""
    import requests
    try:
        response = requests.post(
            'http://localhost:3000/find-definition',
            json={'filePath': 'test.ets', 'line': 0, 'character': 0},
            timeout=5
        )
        if response.status_code == 200:
            print("✅ HTTP API可用")
        else:
            print(f"❌ HTTP API响应异常: {response.status_code}")
    except Exception as e:
        print(f"❌ HTTP API不可用: {e}")
```

### 方案2: 强制激活插件
```python
def force_plugin_activation():
    """强制激活插件"""
    
    # 1. 确保VSCode以正确模式打开
    subprocess.run(['code', '--new-window', '/path/to/arkts/project'])
    time.sleep(3)
    
    # 2. 打开.ets文件
    subprocess.run(['code', '/path/to/arkts/project/src/main/ets/pages/Index.ets'])
    time.sleep(5)
    
    # 3. 发送激活命令
    # 可以通过VSCode命令面板执行插件相关命令
```

### 方案3: 检查插件状态
```python
def check_plugin_status():
    """检查插件状态"""
    
    # 检查端口3000是否被占用
    import subprocess
    result = subprocess.run(['netstat', '-ano'], capture_output=True, text=True)
    if ':3000' in result.stdout:
        print("✅ 端口3000被占用，插件可能已激活")
    else:
        print("❌ 端口3000未被占用，插件未激活")
    
    # 测试HTTP API
    test_http_api()
```

## 最佳实践

### 1. 正确的打开顺序
```python
def correct_open_sequence():
    """正确的打开顺序"""
    
    # 1. 打开项目文件夹
    subprocess.run(['code', '/path/to/arkts/project'])
    time.sleep(3)
    
    # 2. 打开.ets文件
    subprocess.run(['code', '/path/to/arkts/project/src/main/ets/pages/Index.ets'])
    time.sleep(5)
    
    # 3. 验证插件激活
    check_plugin_status()
```

### 2. 等待策略
```python
def wait_for_plugin_activation(max_wait=30):
    """等待插件激活"""
    import time
    import requests
    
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
        except:
            pass
        time.sleep(1)
    
    print(f"❌ 插件在{max_wait}秒内未激活")
    return False
```

### 3. 完整的自动化脚本
```python
def automated_arkts_workflow():
    """完整的ArkTS工作流自动化"""
    
    # 1. 打开项目
    project_path = "/path/to/arkts/project"
    subprocess.run(['code', project_path])
    time.sleep(3)
    
    # 2. 打开.ets文件
    ets_file = f"{project_path}/src/main/ets/pages/Index.ets"
    subprocess.run(['code', ets_file])
    
    # 3. 等待插件激活
    if wait_for_plugin_activation():
        # 4. 执行API调用
        test_http_api()
    else:
        print("❌ 插件激活失败")
```

## 调试建议

### 1. 检查VSCode输出
- 打开VSCode
- 按 `Ctrl+Shift+P`
- 输入 `Developer: Show Logs`
- 查看插件相关日志

### 2. 检查插件状态
- 按 `Ctrl+Shift+P`
- 输入 `Developer: Show Running Extensions`
- 查看Naily插件是否在运行

### 3. 检查端口状态
```cmd
netstat -ano | findstr :3000
```

## 总结

关键是要确保：
1. 打开的是项目文件夹，不是单个文件
2. 打开.ets文件触发插件激活
3. 等待足够时间让插件完全启动
4. 验证HTTP API可用性 