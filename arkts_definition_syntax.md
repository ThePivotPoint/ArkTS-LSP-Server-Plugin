# ArkTS 查找定义语法指南

## 概述
ArkTS支持多种语法元素的定义查找，包括变量、函数、类、接口、装饰器等。

## 1. 变量定义查找

### 基本变量
```typescript
// 可以查找定义的变量类型
let message: string = "Hello World"
const count: number = 42
var globalVar: boolean = true

// 查找 message、count、globalVar 的定义
```

### 对象属性
```typescript
class Hello {
  private name: string = "ArkTS"
  public age: number = 10
  
  // 可以查找 name、age 的定义
}
```

## 2. 函数定义查找

### 普通函数
```typescript
function greet(name: string): string {
  return `Hello ${name}`
}

// 可以查找 greet 函数的定义
```

### 类方法
```typescript
class Calculator {
  add(a: number, b: number): number {
    return a + b
  }
  
  static multiply(x: number, y: number): number {
    return x * y
  }
}

// 可以查找 add、multiply 方法的定义
```

### 箭头函数
```typescript
const sum = (a: number, b: number): number => a + b
const getData = async (): Promise<string> => "data"

// 可以查找 sum、getData 的定义
```

## 3. 类定义查找

### 类声明
```typescript
@Component
export struct MyComponent {
  @State message: string = "Hello"
  
  build() {
    Text(this.message)
  }
}

// 可以查找 MyComponent 类的定义
```

### 接口定义
```typescript
interface User {
  id: number
  name: string
  email: string
}

// 可以查找 User 接口的定义
```

### 类型别名
```typescript
type Point = {
  x: number
  y: number
}

type Status = "loading" | "success" | "error"

// 可以查找 Point、Status 的定义
```

## 4. 装饰器定义查找

### 组件装饰器
```typescript
@Entry
@Component
struct HomePage {
  // 可以查找 @Entry、@Component 的定义
}
```

### 状态装饰器
```typescript
@Component
struct Counter {
  @State count: number = 0
  @Prop title: string
  @Link value: number
  
  // 可以查找 @State、@Prop、@Link 的定义
}
```

### 生命周期装饰器
```typescript
@Component
struct MyComponent {
  aboutToAppear() {
    // 组件即将出现
  }
  
  aboutToDisappear() {
    // 组件即将消失
  }
  
  // 可以查找 aboutToAppear、aboutToDisappear 的定义
}
```

## 5. 导入导出定义查找

### 导入语句
```typescript
import { Text, Button } from '@kit.ArkUI'
import router from '@ohos.router'

// 可以查找 Text、Button、router 的定义
```

### 导出语句
```typescript
export function helper() {
  return "helper"
}

export class Utils {
  static format() {
    return "formatted"
  }
}

// 可以查找 helper、Utils 的定义
```

## 6. 系统API定义查找

### ArkUI组件
```typescript
Text("Hello")
Button("Click me")
Column() {
  // 内容
}
Row() {
  // 内容
}

// 可以查找 Text、Button、Column、Row 的定义
```

### 系统服务
```typescript
import router from '@ohos.router'
import http from '@ohos.net.http'

router.pushUrl({ url: 'pages/Index' })
http.request("https://api.example.com")

// 可以查找 router、http 的定义
```

## 7. 枚举定义查找

```typescript
enum Color {
  Red = "red",
  Green = "green",
  Blue = "blue"
}

// 可以查找 Color 枚举的定义
```

## 8. 命名空间定义查找

```typescript
namespace Utils {
  export function format() {
    return "formatted"
  }
  
  export class Helper {
    static process() {
      return "processed"
    }
  }
}

// 可以查找 Utils 命名空间的定义
```

## 9. 泛型定义查找

```typescript
interface Container<T> {
  value: T
  getValue(): T
}

class Box<T> {
  private item: T
  
  constructor(item: T) {
    this.item = item
  }
  
  getItem(): T {
    return this.item
  }
}

// 可以查找 Container、Box 的定义
```

## 10. 模块定义查找

### 自定义模块
```typescript
// utils.ets
export function formatString(str: string): string {
  return str.toUpperCase()
}

// main.ets
import { formatString } from './utils'

// 可以查找 formatString 的定义
```

## 查找定义的最佳实践

### 1. 光标位置
- 将光标放在符号名称上
- 确保光标在正确的字符位置

### 2. 常见查找位置
```typescript
// 变量名
let message = "Hello"  // 光标在 message 上

// 函数名
function greet() {}    // 光标在 greet 上

// 类名
class MyClass {}       // 光标在 MyClass 上

// 装饰器
@Entry                 // 光标在 @Entry 上
```

### 3. 测试用例
```typescript
// 测试各种定义查找
@Entry
@Component
struct TestComponent {
  @State message: string = "Hello"
  
  build() {
    Column() {
      Text(this.message)
      Button("Click") {
        this.handleClick()
      }
    }
  }
  
  private handleClick() {
    console.log("Clicked")
  }
}

// 可以查找的符号：
// - @Entry
// - @Component
// - TestComponent
// - @State
// - message
// - Column
// - Text
// - Button
// - handleClick
```

## 注意事项

1. **装饰器查找**：装饰器的定义通常在系统库中
2. **系统API查找**：系统API的定义在SDK中
3. **导入路径**：确保导入路径正确
4. **类型定义**：TypeScript类型定义也可以查找
5. **跨文件查找**：支持跨文件的定义查找

## 测试方法

使用我们的客户端测试各种定义查找：

```bash
# 测试变量定义
python simple_arkts_client.py /path/to/file.ets 5 10

# 测试函数定义
python simple_arkts_client.py /path/to/file.ets 10 5

# 测试类定义
python simple_arkts_client.py /path/to/file.ets 15 8

# 测试装饰器定义
python simple_arkts_client.py /path/to/file.ets 1 3
```

这些是ArkTS中主要可以查找定义的语法元素。LSP服务器会根据光标位置和上下文来确定要查找的符号类型。 