import http from 'http';

// 测试不同的定义查找场景
const testCases = [
  {
    name: '测试Index.ets文件中的@Entry',
    filePath: '/Users/feiyu/Desktop/lsp/arkTS/sample/entry/src/main/ets/pages/Index.ets',
    line: 0,
    character: 2
  },
  {
    name: '测试Index.ets文件中的@Component',
    filePath: '/Users/feiyu/Desktop/lsp/arkTS/sample/entry/src/main/ets/pages/Index.ets',
    line: 1,
    character: 2
  },
  {
    name: '测试Index.ets文件中的message变量',
    filePath: '/Users/feiyu/Desktop/lsp/arkTS/sample/entry/src/main/ets/pages/Index.ets',
    line: 3,
    character: 10
  }
];

async function testDefinitionAPI(testCase) {
  const data = JSON.stringify({
    filePath: testCase.filePath,
    line: testCase.line,
    character: testCase.character
  });

  const options = {
    hostname: 'localhost',
    port: 3000,
    path: '/find-definition',
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'Content-Length': data.length
    }
  };

  return new Promise((resolve, reject) => {
    const req = http.request(options, (res) => {
      let responseData = '';
      res.on('data', (chunk) => {
        responseData += chunk;
      });
      
      res.on('end', () => {
        try {
          const result = JSON.parse(responseData);
          resolve({
            statusCode: res.statusCode,
            success: result.success,
            locations: result.locations,
            error: result.error
          });
        } catch (e) {
          resolve({
            statusCode: res.statusCode,
            success: false,
            error: 'Invalid JSON response',
            rawData: responseData
          });
        }
      });
    });

    req.on('error', (e) => {
      reject(e);
    });

    req.write(data);
    req.end();
  });
}

async function runTests() {
  console.log('🚀 开始测试ArkTS定义查找API...\n');
  
  for (const testCase of testCases) {
    console.log(`📝 ${testCase.name}`);
    console.log(`   文件: ${testCase.filePath}`);
    console.log(`   位置: 第${testCase.line + 1}行, 第${testCase.character + 1}列`);
    
    try {
      const result = await testDefinitionAPI(testCase);
      
      if (result.success) {
        if (result.locations && result.locations.length > 0) {
          console.log(`   ✅ 找到定义:`);
          result.locations.forEach((location, index) => {
            console.log(`      ${index + 1}. ${location.uri.replace('file://', '')}`);
            console.log(`         行: ${location.range.start.line + 1}, 列: ${location.range.start.character + 1}`);
          });
        } else {
          console.log(`   ⚠️  未找到定义 (这是正常的，因为某些符号可能没有定义)`);
        }
      } else {
        console.log(`   ❌ 请求失败: ${result.error}`);
      }
    } catch (error) {
      console.log(`   ❌ 网络错误: ${error.message}`);
    }
    
    console.log('');
  }
  
  console.log('🎉 测试完成！');
}

// 运行测试
runTests().catch(console.error); 