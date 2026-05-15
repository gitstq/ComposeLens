<p align="center">
  <img src="https://img.shields.io/badge/Python-3.8+-blue.svg" alt="Python Version">
  <img src="https://img.shields.io/badge/License-MIT-green.svg" alt="License">
  <img src="https://img.shields.io/badge/Zero%20Dependencies-✓-brightgreen.svg" alt="Zero Dependencies">
</p>

<p align="center">
  <a href="README.md">简体中文</a> | <a href="README_EN.md">English</a> | <a href="README_TW.md">繁體中文</a>
</p>

<h1 align="center">🐳 ComposeLens</h1>

<p align="center">
  <strong>轻量级 Docker Compose 智能分析与可视化引擎</strong>
</p>

<p align="center">
  一键分析 Docker Compose 配置 · 生成依赖关系图 · 安全漏洞扫描 · 零依赖纯 Python 实现
</p>

---

## 🎉 项目介绍

**ComposeLens** 是一款专为 DevOps 工程师和开发者设计的 Docker Compose 智能分析工具。它能快速解析 `docker-compose.yml` 文件，生成服务依赖关系图、网络拓扑图，并自动检测潜在的安全风险。

### 🎯 解决的痛点

- **配置复杂难理解**：Docker Compose 文件动辄几十个服务，依赖关系错综复杂
- **安全隐患难发现**：特权容器、敏感端口暴露、明文密码等问题容易被忽视
- **文档缺失难维护**：缺少可视化的架构文档，新人上手困难
- **工具依赖重**：现有工具依赖 PyYAML、Docker SDK 等重型依赖

### ✨ 自研差异化亮点

| 特性 | ComposeLens | 其他工具 |
|------|-------------|----------|
| 零依赖 | ✅ 纯 Python 实现 | ❌ 需要 PyYAML/Docker SDK |
| 安全扫描 | ✅ 20+ 内置规则 | ❌ 需要额外工具 |
| 可视化 | ✅ Mermaid/PlantUML/DOT | ❌ 仅文本输出 |
| TUI 仪表板 | ✅ 终端交互界面 | ❌ 无 |
| 多语言文档 | ✅ 中英繁三语 | ❌ 仅英文 |

---

## ✨ 核心特性

### 📊 智能分析

- **服务依赖解析**：自动构建服务依赖关系图，检测循环依赖
- **网络拓扑分析**：可视化网络连接，识别网络隔离问题
- **卷使用追踪**：追踪卷挂载路径，发现未使用的命名卷
- **端口冲突检测**：自动检测端口映射冲突

### 🔒 安全扫描

- **特权模式检测**：识别 `privileged: true` 配置
- **危险能力警告**：检测 `SYS_ADMIN`、`NET_ADMIN` 等危险能力
- **敏感信息发现**：识别环境变量中的密码、密钥等敏感信息
- **危险端口告警**：检测数据库、Redis 等敏感端口暴露
- **镜像标签检查**：警告使用 `latest` 标签的风险

### 📈 可视化输出

- **Mermaid 图表**：支持 GitHub/GitLab 原生渲染
- **PlantUML 图表**：支持更复杂的 UML 图
- **DOT 格式**：支持 Graphviz 渲染
- **ASCII 艺术图**：终端直接显示
- **HTML 报告**：完整的交互式报告

### 🛠️ 开发者友好

- **零依赖**：无需安装 PyYAML、Docker SDK 等第三方库
- **跨平台**：支持 Windows、macOS、Linux
- **Python 3.8+**：兼容旧版 Python
- **完整类型注解**：支持 IDE 智能提示

---

## 🚀 快速开始

### 📋 环境要求

- Python 3.8 或更高版本
- 无需额外依赖

### 📦 安装

```bash
# 方式一：从源码安装
git clone https://github.com/gitstq/ComposeLens.git
cd ComposeLens
pip install -e .

# 方式二：直接运行
python -m composelens analyze docker-compose.yml
```

### 🎮 基本使用

```bash
# 分析 Docker Compose 文件
composelens analyze docker-compose.yml

# 详细模式
composelens analyze docker-compose.yml -v

# 生成依赖关系图
composelens visualize docker-compose.yml -t dependency -f mermaid

# 安全扫描
composelens security docker-compose.yml

# 生成完整报告
composelens report docker-compose.yml -o ./reports -f html
```

---

## 📖 详细使用指南

### 📊 分析命令

```bash
# 基本分析
composelens analyze docker-compose.yml

# JSON 格式输出
composelens analyze docker-compose.yml -f json

# 详细模式（显示每个服务的详细信息）
composelens analyze docker-compose.yml -v
```

### 📈 可视化命令

```bash
# 生成依赖关系图（默认 Mermaid 格式）
composelens visualize docker-compose.yml -t dependency

# 生成网络拓扑图
composelens visualize docker-compose.yml -t network

# 生成启动流程图
composelens visualize docker-compose.yml -t flow

# 指定输出格式
composelens visualize docker-compose.yml -f plantuml -o diagram.puml
composelens visualize docker-compose.yml -f dot -o graph.dot
composelens visualize docker-compose.yml -f ascii

# 使用暗色主题
composelens visualize docker-compose.yml --theme dark
```

### 🔒 安全扫描命令

```bash
# 完整安全扫描
composelens security docker-compose.yml

# 只显示高风险问题
composelens security docker-compose.yml -l high

# 只显示严重问题
composelens security docker-compose.yml -l critical

# JSON 格式输出
composelens security docker-compose.yml -f json -o security.json
```

### 📄 报告生成命令

```bash
# 生成 HTML 报告
composelens report docker-compose.yml -o ./reports -f html

# 生成 Markdown 报告
composelens report docker-compose.yml -o ./reports -f markdown

# 生成 JSON 数据
composelens report docker-compose.yml -o ./reports -f json
```

### 📊 统计命令

```bash
# 显示统计信息
composelens stats docker-compose.yml

# JSON 格式输出
composelens stats docker-compose.yml -f json
```

---

## 💡 设计思路与迭代规划

### 🏗️ 技术架构

```
ComposeLens
├── parser/          # YAML 解析器（零依赖实现）
├── analyzer/        # 智能分析引擎
├── security/        # 安全扫描引擎
├── visualizer/      # 可视化引擎
└── cli/             # 命令行接口
```

### 🎯 设计理念

1. **零依赖优先**：避免依赖地狱，确保在任何 Python 环境下都能运行
2. **安全第一**：内置安全扫描，帮助开发者发现潜在风险
3. **可视化驱动**：一图胜千言，让配置一目了然
4. **开发者友好**：清晰的 API 设计，方便集成到 CI/CD 流程

### 📅 迭代规划

**v1.1.0（计划中）**
- [ ] 支持更多 Docker Compose 版本语法
- [ ] 添加 Dockerfile 分析功能
- [ ] 支持 Kubernetes YAML 分析

**v1.2.0（计划中）**
- [ ] 集成到 CI/CD 流程
- [ ] 支持 GitHub Actions
- [ ] 添加 SARIF 格式输出

---

## 🤝 贡献指南

我们欢迎所有形式的贡献！

### 📝 提交 Issue

- 请使用 [Issue 模板](https://github.com/gitstq/ComposeLens/issues/new) 提交问题
- 包含完整的复现步骤和环境信息

### 🔧 提交 PR

1. Fork 本仓库
2. 创建特性分支：`git checkout -b feature/amazing-feature`
3. 提交更改：`git commit -m 'feat: add amazing feature'`
4. 推送分支：`git push origin feature/amazing-feature`
5. 创建 Pull Request

### 📋 提交规范

使用 [Conventional Commits](https://www.conventionalcommits.org/) 规范：

- `feat:` 新功能
- `fix:` 修复 Bug
- `docs:` 文档更新
- `refactor:` 代码重构
- `test:` 测试相关

---

## 📄 开源协议

本项目采用 [MIT 协议](LICENSE) 开源。

---

<p align="center">
  Made with ❤️ by ComposeLens Team
</p>
