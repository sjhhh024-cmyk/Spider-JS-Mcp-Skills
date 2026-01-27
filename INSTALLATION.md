# JS Reverse Analyzer MCP Server - 安装指南

## 快速安装

### 1. 安装 Python 依赖

```bash
cd .agent/mcp-servers/js-reverse-analyzer
pip install -r requirements.txt
```

### 2. 安装 Playwright 浏览器

```bash
# 安装 Playwright 浏览器驱动
playwright install chromium

# 如果需要所有浏览器
playwright install
```

### 3. 验证安装

```bash
# 测试 Python 导入
python -c "from playwright.async_api import async_playwright; print('✅ Playwright 安装成功')"

# 测试 jsbeautifier
python -c "import jsbeautifier; print('✅ jsbeautifier 安装成功')"
```

### 4. (可选) 安装 Node.js

`execute_js_safely` 工具需要 Node.js 环境：

```bash
# Windows (使用 Chocolatey)
choco install nodejs

# 或下载安装
# https://nodejs.org/

# 验证
node --version
```

---

## 配置 MCP Server

### 在 Claude Desktop 中配置

编辑 `claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "js-reverse-analyzer": {
      "command": "python",
      "args": [
        "F:\\启云数 联\\工作日志\\2026\\cbc信息采集\\动脉网\\.agent\\mcp-servers\\js-reverse-analyzer\\src\\server.py"
      ]
    }
  }
}
```

### 在其他 MCP 客户端中配置

使用 stdio 协议连接：

```bash
python src/server.py
```

---

## 使用示例

### 1. 检测保护措施

```
AI: 请使用 detect_protection 工具检测 https://www.vbdata.cn/intelList
```

### 2. 静态分析

```
AI: 请使用 analyze_website 工具分析 https://www.vbdata.cn/intelList
```

### 3. 动态分析

```
AI: 请使用 analyze_with_browser 工具在浏览器中分析 https://www.vbdata.cn/intelList
```

### 4. 绕过五秒盾

```
AI: 请使用 bypass_challenge 工具绕过验证挑战
```

### 5. 反混淆代码

```
AI: 请使用 deobfuscate_code 工具反混淆这段 JS 代码
```

---

## 常见问题

### Q: Playwright 安装失败？

**A**: 可能需要系统依赖，参考官方文档：
```bash
playwright install-deps
```

### Q: 浏览器启动失败？

**A**: 检查是否安装了浏览器驱动：
```bash
playwright install chromium --force
```

### Q: 权限问题？

**A**: Windows 需要管理员权限安装某些依赖：
```bash
# 以管理员运行
pip install --user playwright
playwright install
```

### Q: 无头模式失败？

**A**: 某些网站检测 Headless 模式，可以：
1. 使用 `headless=False`（有界面）
2. 使用 stealth 插件（已集成）

---

## 性能优化建议

1. **浏览器复用**：多次调用时复用浏览器实例
2. **并发控制**：限制同时运行的浏览器数量
3. **缓存策略**：缓存已分析的 JS 文件

---

## 下一步

- ✅ 安装完成后，在 AI 中测试工具
- 📚 查看 `walkthrough.md` 了解详细功能
- 🎯 查看 `implementation_plan.md` 了解架构

---

**安装帮助**: 如有问题，请查看日志或联系开发者
