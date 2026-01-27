# 快速开始指南

## 安装

### 1. 克隆或复制项目

```bash
cd .agent/mcp-servers/js-reverse-analyzer
```

### 2. 安装依赖

```bash
pip install -r requirements.txt
```

### 3. 配置 MCP 客户端

根据你使用的 MCP 客户端，添加配置：

#### Claude Desktop

编辑 `~/Library/Application Support/Claude/claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "js-reverse-analyzer": {
      "command": "python",
      "args": ["/path/to/.agent/mcp-servers/js-reverse-analyzer/src/server.py"]
    }
  }
}
```

#### Cline (VS Code)

编辑 VS Code 设置中的 MCP 配置：

```json
{
  "mcp.servers": {
    "js-reverse-analyzer": {
      "command": "python",
      "args": ["F:/启云数联/工作日志/2026/cbc信息采集/动脉网/.agent/mcp-servers/js-reverse-analyzer/src/server.py"]
    }
  }
}
```

## 使用示例

### 1. 分析网站（完整流程）

```
请使用 js-reverse-analyzer 分析 https://example.com 的加密算法
```

AI 会自动调用以下工具：
1. `analyze_website` - 分析网站
2. `detect_crypto_algorithm` - 检测算法
3. `generate_python_code` - 生成代码
4. `generate_report` - 生成报告

### 2. 仅提取 JS 文件

```
从 https://example.com 提取所有 JS 文件
```

### 3. 检测特定代码的算法

```
检测以下 JS 代码使用了什么加密算法：
var hash = md5(data + timestamp);
```

### 4. 生成 Python 代码

```
为 MD5 签名算法生成 Python 实现代码
```

## 进阶用法

### 自定义分析深度

```json
{
  "tool": "analyze_website",
  "arguments": {
    "url": "https://example.com",
    "focus": "signature",
    "depth": "deep"
  }
}
```

### 批量分析

```python
urls = [
    "https://example1.com",
    "https://example2.com"
]

for url in urls:
    result = mcp.call_tool("analyze_website", {"url": url})
    # 处理结果...
```

## 故障排除

### 问题：ImportError: No module named 'mcp'

解决方案：
```bash
pip install mcp
```

### 问题：无法连接到 MCP Server

解决方案：
1. 检查 Python 路径是否正确
2. 确认 server.py 有执行权限
3. 查看日志文件

### 问题：检测不到算法

解决方案：
1. 尝试使用 `beautify_js` 先美化代码
2. 增加分析深度为 `deep`
3. 手动指定代码片段进行分析

## 下一步

- 查看 [README.md](README.md) 了解完整功能
- 参考 [examples/](examples/) 查看更多示例
- 阅读 API 文档了解所有工具

## 获取帮助

遇到问题？
1. 查看日志文件
2. 提交 Issue
3. 参考示例代码
