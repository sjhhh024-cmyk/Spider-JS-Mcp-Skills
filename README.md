# JS Reverse Analyzer MCP Server

强大的 JavaScript 逆向分析 MCP Server，支持静态分析 + 动态执行 + 智能检测。

## ✨ 特性

- 🔍 **静态分析**：提取 JS 文件，检测加密算法（MD5, SHA, AES, RSA, CRC32 等）
- 🌐 **动态执行**：使用 Playwright 在真实浏览器中执行和拦截请求
- 🛡️ **五秒盾破解**：自动绕过验证挑战（Cloudflare, 五秒盾等）
- 🧹 **JS 反混淆**：解码混淆代码，提高可读性
- 🤖 **智能检测**：自动识别保护措施并推荐最优分析策略
- 🐍 **代码生成**：自动生成 Python 实现代码

## 🚀 快速开始

### 方式 1: 使用 uvx（推荐）

```bash
# 从 git 仓库直接运行（无需 clone）
uvx --from git+https://github.com/yourusername/js-reverse-analyzer-mcp js-reverse-analyzer

# 或者添加到 MCP 配置（推荐）
# 见下方"MCP 客户端配置"部分
```

### 方式 2: 本地安装

```bash
# Clone 仓库
git clone https://github.com/yourusername/js-reverse-analyzer-mcp.git
cd js-reverse-analyzer-mcp

# 安装依赖
pip install -e .

# 安装 Playwright 浏览器
playwright install chromium

# 运行服务器
js-reverse-analyzer
```

## 📋 MCP 客户端配置

### Claude Desktop

编辑 `claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "js-reverse-analyzer": {
      "command": "uvx",
      "args": [
        "--from",
        "git+https://github.com/yourusername/js-reverse-analyzer-mcp",
        "js-reverse-analyzer"
      ]
    }
  }
}
```

### Cline / Roo-Cline / Codex CLI

在 MCP 配置中添加：

```toml
[mcp_servers.js-reverse-analyzer]
command = "uvx"
args = [
    "--from",
    "git+https://github.com/yourusername/js-reverse-analyzer-mcp",
    "js-reverse-analyzer"
]
```

### 本地开发配置

如果您正在本地开发，使用绝对路径：

```json
{
  "mcpServers": {
    "js-reverse-analyzer": {
      "command": "python",
      "args": [
        "F:\\启云数联\\工作日志\\2026\\cbc信息采集\\动脉网\\.agent\\mcp-servers\\js-reverse-analyzer\\src\\server.py"
      ]
    }
  }
}
```

## 🛠️ 可用工具

### 静态分析工具

1. **analyze_website** - 分析网站的 JS 加密算法
2. **extract_js_files** - 提取页面中的所有 JS 文件
3. **detect_crypto_algorithm** - 检测 JS 代码中的加密算法
4. **generate_python_code** - 生成 Python 实现代码
5. **generate_report** - 生成完整的逆向分析报告
6. **validate_signature** - 验证签名算法正确性
7. **analyze_api_request** - 分析 API 请求参数和签名
8. **beautify_js** - 美化 JS 代码

### 动态执行工具（新增）

9. **analyze_with_browser** - 在真实浏览器中动态分析
10. **bypass_challenge** - 自动绕过验证挑战（五秒盾等）
11. **execute_js_safely** - 安全执行 JS 代码
12. **detect_protection** - 检测反爬虫保护措施
13. **deobfuscate_code** - 反混淆 JS 代码

## 💡 使用示例

### 示例 1: 智能分析网站

```
AI: 请分析 https://www.vbdata.cn/intelList 的 JS 加密算法

MCP Server 会自动：
1. 使用 detect_protection 检测保护措施
2. 根据检测结果选择最优策略（静态/动态）
3. 分析并返回加密算法详情
4. 生成 Python 实现代码
```

### 示例 2: 绕过五秒盾

```
AI: 请绕过 <五秒盾网站> 的验证

MCP Server 会：
1. 启动浏览器（可见模式）
2. 访问网站
3. 等待验证完成
4. 提取验证 Cookie
5. 返回可用的请求头
```

### 示例 3: 反混淆代码

```
AI: 请反混淆这段 JS 代码：
var _0x1234='\x48\x65\x6c\x6c\x6f';

MCP Server 会返回：
var var_0 = 'Hello';
```

## 📦 依赖要求

- Python >= 3.10
- Playwright (自动安装浏览器驱动)
- Node.js (可选，用于 execute_js_safely)

## 🏗️ 项目结构

```
js-reverse-analyzer-mcp/
├── src/
│   ├── server.py                 # MCP Server 主程序
│   ├── analyzers/                # 分析器模块
│   │   ├── js_analyzer.py        # JS 文件分析
│   │   ├── crypto_detector.py    # 加密算法检测
│   │   ├── browser_executor.py   # 浏览器自动化
│   │   ├── protection_detector.py # 保护检测
│   │   ├── smart_analyzer.py     # 智能分析编排
│   │   └── report_generator.py   # 报告生成
│   └── utils/                    # 工具模块
│       ├── http_client.py        # HTTP 客户端
│       └── deobfuscator.py       # JS 反混淆
├── pyproject.toml                # 项目配置
├── README.md                     # 本文件
└── INSTALLATION.md               # 详细安装指南
```

## 🎯 核心能力

### 支持的加密算法
- MD5, SHA-1, SHA-256, SHA-512
- AES, RSA, DES, 3DES
- CRC32, Base64
- 自定义签名算法

### 支持的验证挑战
- Cloudflare 5-second challenge
- 五秒盾 (国内常见)
- reCAPTCHA (检测)
- 阿里云盾

### 反混淆能力
- 十六进制/Unicode 解码
- 变量名还原
- 数组访问简化
- 死代码移除
- AST 美化

## 📚 文档

- [安装指南](INSTALLATION.md) - 详细的安装和配置说明
- [使用示例](examples/) - 实际使用案例
- [API 文档](docs/API.md) - 工具 API 参考（待完善）

## 🤝 贡献

欢迎 Pull Requests！

## 📄 许可证

MIT License

## 🙏 致谢

- [MCP SDK](https://github.com/modelcontextprotocol/python-sdk)
- [Playwright](https://playwright.dev/)
- [jsbeautifier](https://github.com/beautify-web/js-beautify)

## 📮 联系方式

- Issues: https://github.com/yourusername/js-reverse-analyzer-mcp/issues
- Email: your.email@example.com

---

**⭐ 如果这个项目对您有帮助，请给个 Star！**
