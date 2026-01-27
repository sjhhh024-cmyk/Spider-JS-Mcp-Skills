# MCP 客户端配置示例

本文档提供了在各种 MCP 客户端中配置 js-reverse-analyzer 的示例。

## Claude Desktop

### Windows

编辑 `%APPDATA%\Claude\claude_desktop_config.json`:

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

### macOS/Linux

编辑 `~/.config/claude/claude_desktop_config.json`:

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

## Cline / Roo-Cline

在项目的 `.mcp.toml` 或全局配置中：

```toml
[mcp_servers.js-reverse-analyzer]
command = "uvx"
args = [
    "--from",
    "git+https://github.com/yourusername/js-reverse-analyzer-mcp",
    "js-reverse-analyzer"
]
```

## Codex CLI

在 `~/.codex/config.toml` 或项目配置中：

```toml
[mcp_servers.js-reverse-analyzer]
command = "uvx"
args = [
    "--from",
    "git+https://github.com/yourusername/js-reverse-analyzer-mcp",
    "js-reverse-analyzer"
]
```

## 本地开发配置

如果您正在本地开发此 MCP Server：

### Claude Desktop

```json
{
  "mcpServers": {
    "js-reverse-analyzer": {
      "command": "python",
      "args": [
        "/absolute/path/to/js-reverse-analyzer-mcp/src/server.py"
      ]
    }
  }
}
```

### Cline / Codex CLI

```toml
[mcp_servers.js-reverse-analyzer]
command = "python"
args = ["/absolute/path/to/js-reverse-analyzer-mcp/src/server.py"]
```

## 使用特定Git分支或提交

### 使用特定分支

```json
{
  "command": "uvx",
  "args": [
    "--from",
    "git+https://github.com/yourusername/js-reverse-analyzer-mcp@dev",
    "js-reverse-analyzer"
  ]
}
```

### 使用特定提交

```json
{
  "command": "uvx",
  "args": [
    "--from",
    "git+https://github.com/yourusername/js-reverse-analyzer-mcp@abc123",
    "js-reverse-analyzer"
  ]
}
```

## 验证配置

配置完成后，重启 MCP 客户端，然后测试：

```
AI: 请列出 js-reverse-analyzer 的所有工具
```

应该能看到 13 个工具的列表。

## 故障排除

### 问题: uvx 命令找不到

**解决方案**: 安装 uv
```bash
pip install uv
```

### 问题: Playwright 浏览器未安装

**解决方案**: 
```bash
playwright install chromium
```

### 问题: 权限错误

**解决方案**: 
- Windows: 以管理员运行命令提示符
- macOS/Linux: 使用 `sudo` 或修复文件权限

### 问题: Git 仓库访问失败

**解决方案**: 
1. 检查网络连接
2. 确认 Git URL 正确
3. 如果是私有仓库，配置 SSH 密钥或访问令牌

## 高级配置

### 设置环境变量

某些客户端支持环境变量：

```json
{
  "mcpServers": {
    "js-reverse-analyzer": {
      "command": "uvx",
      "args": ["--from", "git+https://...", "js-reverse-analyzer"],
      "env": {
        "PLAYWRIGHT_BROWSERS_PATH": "/custom/path/to/browsers",
        "LOG_LEVEL": "DEBUG"
      }
    }
  }
}
```

### 自定义工作目录

```json
{
  "mcpServers": {
    "js-reverse-analyzer": {
      "command": "uvx",
      "args": ["--from", "git+https://...", "js-reverse-analyzer"],
      "cwd": "/path/to/working/directory"
    }
  }
}
```

---

**提示**: 修改配置后需要完全重启 MCP 客户端才能生效。
