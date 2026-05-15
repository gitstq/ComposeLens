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
  <strong>輕量級 Docker Compose 智能分析與視覺化引擎</strong>
</p>

<p align="center">
  一鍵分析 Docker Compose 設定檔 · 產生依賴關係圖 · 安全漏洞掃描 · 零依賴純 Python 實作
</p>

---

## 🎉 專案介紹

**ComposeLens** 是一款專為 DevOps 工程師和開發者設計的 Docker Compose 智能分析工具。它能快速解析 `docker-compose.yml` 檔案，產生服務依賴關係圖、網路拓撲圖，並自動檢測潛在的安全風險。

### 🎯 解決的痛點

- **設定複雜難理解**：Docker Compose 檔案動輒數十個服務，依賴關係錯綜複雜
- **安全隱患難發現**：特權容器、敏感埠暴露、明文密碼等問題容易被忽視
- **文件缺失難維護**：缺少視覺化的架構文件，新人上手困難
- **工具依賴重**：現有工具依賴 PyYAML、Docker SDK 等重型依賴

### ✨ 自研差異化亮點

| 特性 | ComposeLens | 其他工具 |
|------|-------------|----------|
| 零依賴 | ✅ 純 Python 實作 | ❌ 需要 PyYAML/Docker SDK |
| 安全掃描 | ✅ 20+ 內建規則 | ❌ 需要額外工具 |
| 視覺化 | ✅ Mermaid/PlantUML/DOT | ❌ 僅文字輸出 |
| TUI 儀表板 | ✅ 終端互動介面 | ❯ 無 |
| 多語言文件 | ✅ 中英繁三語 | ❯ 僅英文 |

---

## ✨ 核心特性

### 📊 智能分析

- **服務依賴解析**：自動建構服務依賴關係圖，檢測循環依賴
- **網路拓撲分析**：視覺化網路連線，識別網路隔離問題
- **磁碟區使用追蹤**：追蹤磁碟區掛載路徑，發現未使用的命名磁碟區
- **埠衝突檢測**：自動檢測埠對應衝突

### 🔒 安全掃描

- **特權模式檢測**：識別 `privileged: true` 設定
- **危險能力警告**：檢測 `SYS_ADMIN`、`NET_ADMIN` 等危險能力
- **敏感資訊發現**：識別環境變數中的密碼、金鑰等敏感資訊
- **危險埠警報**：檢測資料庫、Redis 等敏感埠暴露
- **映像標籤檢查**：警告使用 `latest` 標籤的風險

### 📈 視覺化輸出

- **Mermaid 圖表**：支援 GitHub/GitLab 原生渲染
- **PlantUML 圖表**：支援更複雜的 UML 圖
- **DOT 格式**：支援 Graphviz 渲染
- **ASCII 藝術圖**：終端直接顯示
- **HTML 報告**：完整的互動式報告

### 🛠️ 開發者友善

- **零依賴**：無需安裝 PyYAML、Docker SDK 等第三方函式庫
- **跨平台**：支援 Windows、macOS、Linux
- **Python 3.8+**：相容舊版 Python
- **完整型別註解**：支援 IDE 智能提示

---

## 🚀 快速開始

### 📋 環境需求

- Python 3.8 或更高版本
- 無需額外依賴

### 📦 安裝

```bash
# 方式一：從原始碼安裝
git clone https://github.com/gitstq/ComposeLens.git
cd ComposeLens
pip install -e .

# 方式二：直接執行
python -m composelens analyze docker-compose.yml
```

### 🎮 基本使用

```bash
# 分析 Docker Compose 檔案
composelens analyze docker-compose.yml

# 詳細模式
composelens analyze docker-compose.yml -v

# 產生依賴關係圖
composelens visualize docker-compose.yml -t dependency -f mermaid

# 安全掃描
composelens security docker-compose.yml

# 產生完整報告
composelens report docker-compose.yml -o ./reports -f html
```

---

## 📖 詳細使用指南

### 📊 分析命令

```bash
# 基本分析
composelens analyze docker-compose.yml

# JSON 格式輸出
composelens analyze docker-compose.yml -f json

# 詳細模式（顯示每個服務的詳細資訊）
composelens analyze docker-compose.yml -v
```

### 📈 視覺化命令

```bash
# 產生依賴關係圖（預設 Mermaid 格式）
composelens visualize docker-compose.yml -t dependency

# 產生網路拓撲圖
composelens visualize docker-compose.yml -t network

# 產生啟動流程圖
composelens visualize docker-compose.yml -t flow

# 指定輸出格式
composelens visualize docker-compose.yml -f plantuml -o diagram.puml
composelens visualize docker-compose.yml -f dot -o graph.dot
composelens visualize docker-compose.yml -f ascii

# 使用暗色主題
composelens visualize docker-compose.yml --theme dark
```

### 🔒 安全掃描命令

```bash
# 完整安全掃描
composelens security docker-compose.yml

# 只顯示高風險問題
composelens security docker-compose.yml -l high

# 只顯示嚴重問題
composelens security docker-compose.yml -l critical

# JSON 格式輸出
composelens security docker-compose.yml -f json -o security.json
```

### 📄 報告產生命令

```bash
# 產生 HTML 報告
composelens report docker-compose.yml -o ./reports -f html

# 產生 Markdown 報告
composelens report docker-compose.yml -o ./reports -f markdown

# 產生 JSON 資料
composelens report docker-compose.yml -o ./reports -f json
```

### 📊 統計命令

```bash
# 顯示統計資訊
composelens stats docker-compose.yml

# JSON 格式輸出
composelens stats docker-compose.yml -f json
```

---

## 💡 設計思路與迭代規劃

### 🏗️ 技術架構

```
ComposeLens
├── parser/          # YAML 解析器（零依賴實作）
├── analyzer/        # 智能分析引擎
├── security/        # 安全掃描引擎
├── visualizer/      # 視覺化引擎
└── cli/             # 命令列介面
```

### 🎯 設計理念

1. **零依賴優先**：避免依賴地獄，確保在任何 Python 環境下都能執行
2. **安全第一**：內建安全掃描，幫助開發者發現潛在風險
3. **視覺化驅動**：一圖勝千言，讓設定一目了然
4. **開發者友善**：清晰的 API 設計，方便整合到 CI/CD 流程

### 📅 迭代規劃

**v1.1.0（計劃中）**
- [ ] 支援更多 Docker Compose 版本語法
- [ ] 新增 Dockerfile 分析功能
- [ ] 支援 Kubernetes YAML 分析

**v1.2.0（計劃中）**
- [ ] 整合到 CI/CD 流程
- [ ] 支援 GitHub Actions
- [ ] 新增 SARIF 格式輸出

---

## 🤝 貢獻指南

我們歡迎所有形式的貢獻！

### 📝 提交 Issue

- 請使用 [Issue 範本](https://github.com/gitstq/ComposeLens/issues/new) 提交問題
- 包含完整的重現步驟和環境資訊

### 🔧 提交 PR

1. Fork 本儲存庫
2. 建立特性分支：`git checkout -b feature/amazing-feature`
3. 提交變更：`git commit -m 'feat: add amazing feature'`
4. 推送分支：`git push origin feature/amazing-feature`
5. 建立 Pull Request

### 📋 提交規範

使用 [Conventional Commits](https://www.conventionalcommits.org/) 規範：

- `feat:` 新功能
- `fix:` 修復 Bug
- `docs:` 文件更新
- `refactor:` 程式碼重構
- `test:` 測試相關

---

## 📄 開源授權

本專案採用 [MIT 授權條款](LICENSE) 開源。

---

<p align="center">
  Made with ❤️ by ComposeLens Team
</p>
