## MCP 工具快速参考

当在使用 JS Reverse Analyzer Skill 时遇到以下情况，立即切换到对应的 MCP 工具：

### 13 个可用的 MCP 工具

#### 静态分析工具（8个）

1. **analyze_website**
   - 自动分析网站的 JS 加密算法
   - 适用于：标准网站，无复杂保护

2. **extract_js_files**
   - 提取页面中的所有 JS 文件
   - 适用于：快速获取 JS 文件列表

3. **detect_crypto_algorithm**
   - 检测 JS 代码中的加密算法
   - 适用于：识别算法类型（MD5, AES, RSA等）

4. **generate_python_code**
   - 自动生成 Python 实现代码
   - 适用于：已知算法，需要快速生成代码

5. **generate_report**
   - 生成完整的分析报告
   - 适用于：标准化报告生成

6. **validate_signature**
   - 验证签名算法的正确性
   - 适用于：测试已实现的算法

7. **analyze_api_request**
   - 分析 API 请求的参数和签名
   - 适用于：API 接口分析

8. **beautify_js**
   - 美化压缩的 JS 代码
   - 适用于：代码格式化

#### 动态执行工具（5个）⚡ 关键工具

9. **analyze_with_browser** 🌟
   - 在真实浏览器环境中分析
   - **使用场景**：
     - ✅ JS 在运行时动态生成签名
     - ✅ 需要浏览器 API（canvas, WebGL等）
     - ✅ Cookie/LocalStorage 中有关键数据
     - ✅ 需要拦截网络请求
   
10. **bypass_challenge** 🛡️
    - 自动绕过验证挑战
    - **使用场景**：
      - ✅ 五秒盾（看到"正在检测..."）
      - ✅ Cloudflare 挑战
      - ✅ reCAPTCHA 验证
      - ✅ 其他人机验证
    
11. **execute_js_safely** 🔒
    - 在隔离环境中执行 JS 代码
    - **使用场景**：
      - ✅ 需要测试 JS 代码片段
      - ✅ 提取算法运行结果
      - ✅ 验证 JS 逻辑
    
12. **detect_protection** 🔍
    - 自动检测反爬保护措施
    - **使用场景**：
      - ✅ 不确定网站保护程度
      - ✅ 需要推荐分析策略
      - ✅ 分析前的预检查
    
13. **deobfuscate_code** 🧹
    - 反混淆 JavaScript 代码
    - **使用场景**：
      - ✅ 变量名混淆 `_0x1234`
      - ✅ 字符串编码 `\x48\x65`
      - ✅ 代码压缩成一行
      - ✅ 数组索引混淆

---

## 决策树：何时使用哪个工具

```
开始分析
  │
  ├─→ 遇到验证页面？
  │     └─→ YES → 使用 bypass_challenge
  │
  ├─→ JS 代码严重混淆？
  │     └─→ YES → 使用 deobfuscate_code
  │
  ├─→ 不确定保护程度？
  │     └─→ YES → 使用 detect_protection (检测后再决定)
  │
  ├─→ 需要动态执行？
  │     └─→ YES → 使用 analyze_with_browser
  │
  └─→ 简单网站，可直读？
        └─→ YES → 使用 Skill 传统流程
```

---

## 使用示例

### 示例 1：先检测，再决策

```
1. AI: 使用 detect_protection 工具检测 https://www.example.com
2. 工具返回：有五秒盾保护
3. AI: 使用 bypass_challenge 工具绕过验证
4. 成功后：继续使用 analyze_with_browser 动态分析
```

### 示例 2：混淆代码处理流程

```
1. AI: 读取 JS 文件
2. 发现代码严重混淆
3. AI: 使用 deobfuscate_code 工具反混淆
4. 获得清晰代码后：继续 Skill 传统分析
```

### 示例 3：完全自动化

```
用户: 分析 https://www.example.com 的 JS 加密算法

AI 执行:
1. detect_protection → 检测保护
2. (如有挑战) bypass_challenge → 绕过
3. analyze_with_browser → 浏览器分析
4. deobfuscate_code → 反混淆（如果需要）
5. 生成报告和代码
```

---

**记住**：MCP 工具是 Skill 的增强，遇到困难时优先使用 MCP 工具，而不是强行用传统方法！
