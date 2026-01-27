# 🚀 Git 仓库发布指南

本文档指导您如何将 JS Reverse Analyzer MCP Server 发布到 GitHub，以便通过 `uvx` 使用。

## 📋 前置准备

✅ 已完成 git 初始化和首次提交  
✅ 已创建所有必要文件（pyproject.toml, README.md 等）  
⬜ 需要 GitHub 账号  
⬜ 需要创建远程仓库  

---

## 步骤 1: 在 GitHub 创建仓库

### 方式 A: 通过 GitHub 网站

1. 访问 https://github.com/new
2. 填写仓库信息：
   - **Repository name**: `js-reverse-analyzer-mcp`
   - **Description**: `MCP Server for JavaScript reverse engineering with dynamic execution`
   - **Visibility**: Public（或 Private，根据需求）
   - **不要**勾选 "Initialize this repository with a README"（我们已经有了）

3. 点击 "Create repository"

### 方式 B: 使用 GitHub CLI（如果已安装 gh）

```bash
cd F:\启云数联\工作日志\2026\cbc信息采集\动脉网\.agent\mcp-servers\js-reverse-analyzer

gh repo create js-reverse-analyzer-mcp --public --source=. --remote=origin --push
```

---

## 步骤 2: 添加远程仓库并推送

### 如果通过网站创建：

```bash
# 进入项目目录
cd F:\启云数联\工作日志\2026\cbc信息采集\动脉网\.agent\mcp-servers\js-reverse-analyzer

# 添加远程仓库（替换 yourusername）
git remote add origin https://github.com/yourusername/js-reverse-analyzer-mcp.git

# 推送到 GitHub
git branch -M main
git push -u origin main
```

### 如果使用 SSH：

```bash
git remote add origin git@github.com:yourusername/js-reverse-analyzer-mcp.git
git branch -M main
git push -u origin main
```

---

## 步骤 3: 验证发布

1. 访问您的仓库页面: `https://github.com/yourusername/js-reverse-analyzer-mcp`
2. 确认所有文件都已上传
3. README.md 应该自动显示在首页

---

## 步骤 4: 配置 MCP 客户端

### Claude Desktop 配置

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

**重要**: 替换 `yourusername` 为您的 GitHub 用户名！

### Codex CLI / Cline 配置

在配置文件中添加：

```toml
[mcp_servers.js-reverse-analyzer]
command = "uvx"
args = [
    "--from",
    "git+https://github.com/yourusername/js-reverse-analyzer-mcp",
    "js-reverse-analyzer"
]
```

---

## 步骤 5: 安装 Playwright（首次使用）

配置完成后，首次使用需要安装 Playwright 浏览器：

```bash
# 自动触发（当 AI 调用动态工具时）
# 或手动安装
playwright install chromium
```

---

## 步骤 6: 测试安装

重启 MCP 客户端，然后测试：

```
AI: 请列出 js-reverse-analyzer 的所有可用工具
```

应该能看到 13 个工具的列表。

---

## 🔄 后续更新流程

### 1. 修改代码

```bash
# 进行修改...
```

### 2. 提交更改

```bash
git add .
git commit -m "feat: 添加新功能"
git push
```

### 3. 创建版本标签（可选）

```bash
git tag v1.0.1
git push --tags
```

### 4. 用户更新

用户无需操作，`uvx` 会自动使用最新版本。

如果需要固定版本，可以使用标签：

```json
{
  "args": [
    "--from",
    "git+https://github.com/yourusername/js-reverse-analyzer-mcp@v1.0.1",
    "js-reverse-analyzer"
  ]
}
```

---

## 📦 发布到 PyPI（可选）

如果想让用户通过 `pip install` 安装：

### 1. 构建包

```bash
pip install build twine
python -m build
```

### 2. 发布到 TestPyPI（测试）

```bash
python -m twine upload --repository testpypi dist/*
```

### 3. 发布到 PyPI

```bash
python -m twine upload dist/*
```

### 4. 用户安装

```bash
pip install js-reverse-analyzer-mcp
js-reverse-analyzer
```

---

## 🔒 私有仓库配置

如果使用私有仓库：

### 1. 生成 GitHub Personal Access Token

1. 访问 https://github.com/settings/tokens
2. Generate new token (classic)
3. 勾选 `repo` 权限
4. 保存 token

### 2. 在 MCP 配置中使用

```json
{
  "args": [
    "--from",
    "git+https://YOUR_TOKEN@github.com/yourusername/js-reverse-analyzer-mcp",
    "js-reverse-analyzer"
  ]
}
```

**注意**: 不要将包含 token 的配置文件提交到 git！

---

## 🐛 故障排除

### 问题: git push 失败（403 错误）

**解决方案**: 
1. 检查 GitHub 凭据
2. 使用 SSH 而不是 HTTPS
3. 配置 Git 凭据管理器

### 问题: uvx 找不到包

**解决方案**:
1. 确认仓库是 public
2. 检查 Git URL 是否正确
3. 等待几分钟（GitHub 缓存）

### 问题: Playwright 安装失败

**解决方案**:
```bash
playwright install-deps
playwright install chromium --force
```

---

## 📝 最佳实践

### 1. 版本管理

使用语义化版本号（Semantic Versioning）：
- `v1.0.0` - 主版本（breaking changes）
- `v1.1.0` - 次版本（新功能）
- `v1.0.1` - 补丁版本（bug 修复）

### 2. Changelog

维护 `CHANGELOG.md` 记录版本变更：

```markdown
# Changelog

## [1.0.0] - 2026-01-27
### Added
- Initial release
- 13 MCP tools
- Dynamic execution with Playwright
```

### 3. 文档

保持文档更新：
- README.md - 项目介绍和快速开始
- INSTALLATION.md - 详细安装指南
- MCP_CONFIG.md - 配置示例
- API.md - 工具 API 文档（待创建）

---

## ✅ 完成检查清单

- [ ] GitHub 仓库已创建
- [ ] 代码已推送到 main 分支
- [ ] README.md 在仓库首页正确显示
- [ ] MCP 客户端配置已更新
- [ ] 工具列表能正常显示（13 个）
- [ ] 动态工具能正常工作
- [ ] Playwright 浏览器已安装

---

**🎉 恭喜！您的 MCP Server 现在可以通过 uvx 从 Git 仓库使用了！**

---

## 快速命令参考

```bash
# 克隆项目
git clone https://github.com/yourusername/js-reverse-analyzer-mcp.git

# 进入目录
cd js-reverse-analyzer-mcp

# 查看状态
git status

# 添加文件
git add .

# 提交
git commit -m "描述"

# 推送
git push

# 创建标签
git tag v1.0.0
git push --tags

# 查看远程仓库
git remote -v
```
