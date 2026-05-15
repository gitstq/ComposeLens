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
  <strong>Lightweight Docker Compose Intelligent Analysis & Visualization Engine</strong>
</p>

<p align="center">
  One-click Docker Compose analysis · Dependency graph generation · Security vulnerability scanning · Zero-dependency pure Python
</p>

---

## 🎉 Introduction

**ComposeLens** is an intelligent Docker Compose analysis tool designed for DevOps engineers and developers. It quickly parses `docker-compose.yml` files, generates service dependency graphs, network topology diagrams, and automatically detects potential security risks.

### 🎯 Problems We Solve

- **Complex configurations**: Docker Compose files with dozens of services have intricate dependency relationships
- **Hidden security risks**: Privileged containers, sensitive port exposure, plaintext passwords are easily overlooked
- **Missing documentation**: Lack of visual architecture documentation makes onboarding difficult
- **Heavy dependencies**: Existing tools require PyYAML, Docker SDK, and other heavy dependencies

### ✨ Key Differentiators

| Feature | ComposeLens | Other Tools |
|---------|-------------|-------------|
| Zero Dependencies | ✅ Pure Python | ❌ Requires PyYAML/Docker SDK |
| Security Scanning | ✅ 20+ built-in rules | ❌ Needs extra tools |
| Visualization | ✅ Mermaid/PlantUML/DOT | ❌ Text-only output |
| TUI Dashboard | ✅ Terminal interface | ❌ None |
| Multi-language Docs | ✅ EN/ZH/ZH-TW | ❌ English only |

---

## ✨ Core Features

### 📊 Intelligent Analysis

- **Service Dependency Resolution**: Automatically build service dependency graphs, detect circular dependencies
- **Network Topology Analysis**: Visualize network connections, identify network isolation issues
- **Volume Usage Tracking**: Track volume mount paths, discover unused named volumes
- **Port Conflict Detection**: Automatically detect port mapping conflicts

### 🔒 Security Scanning

- **Privileged Mode Detection**: Identify `privileged: true` configurations
- **Dangerous Capability Warnings**: Detect `SYS_ADMIN`, `NET_ADMIN`, and other dangerous capabilities
- **Sensitive Information Discovery**: Identify passwords, keys, and other sensitive data in environment variables
- **Dangerous Port Alerts**: Detect database, Redis, and other sensitive port exposures
- **Image Tag Inspection**: Warn about risks of using `latest` tags

### 📈 Visualization Output

- **Mermaid Diagrams**: Native GitHub/GitLab rendering support
- **PlantUML Diagrams**: Support for more complex UML diagrams
- **DOT Format**: Graphviz rendering support
- **ASCII Art**: Direct terminal display
- **HTML Reports**: Complete interactive reports

### 🛠️ Developer Friendly

- **Zero Dependencies**: No need for PyYAML, Docker SDK, or other third-party libraries
- **Cross-Platform**: Windows, macOS, Linux support
- **Python 3.8+**: Compatible with older Python versions
- **Complete Type Annotations**: IDE intelligent hints support

---

## 🚀 Quick Start

### 📋 Requirements

- Python 3.8 or higher
- No additional dependencies required

### 📦 Installation

```bash
# Method 1: Install from source
git clone https://github.com/gitstq/ComposeLens.git
cd ComposeLens
pip install -e .

# Method 2: Run directly
python -m composelens analyze docker-compose.yml
```

### 🎮 Basic Usage

```bash
# Analyze Docker Compose file
composelens analyze docker-compose.yml

# Verbose mode
composelens analyze docker-compose.yml -v

# Generate dependency graph
composelens visualize docker-compose.yml -t dependency -f mermaid

# Security scan
composelens security docker-compose.yml

# Generate complete report
composelens report docker-compose.yml -o ./reports -f html
```

---

## 📖 Detailed Usage Guide

### 📊 Analyze Command

```bash
# Basic analysis
composelens analyze docker-compose.yml

# JSON format output
composelens analyze docker-compose.yml -f json

# Verbose mode (show details for each service)
composelens analyze docker-compose.yml -v
```

### 📈 Visualize Command

```bash
# Generate dependency graph (default Mermaid format)
composelens visualize docker-compose.yml -t dependency

# Generate network topology diagram
composelens visualize docker-compose.yml -t network

# Generate startup flow diagram
composelens visualize docker-compose.yml -t flow

# Specify output format
composelens visualize docker-compose.yml -f plantuml -o diagram.puml
composelens visualize docker-compose.yml -f dot -o graph.dot
composelens visualize docker-compose.yml -f ascii

# Use dark theme
composelens visualize docker-compose.yml --theme dark
```

### 🔒 Security Scan Command

```bash
# Complete security scan
composelens security docker-compose.yml

# Show only high-risk issues
composelens security docker-compose.yml -l high

# Show only critical issues
composelens security docker-compose.yml -l critical

# JSON format output
composelens security docker-compose.yml -f json -o security.json
```

### 📄 Report Generation Command

```bash
# Generate HTML report
composelens report docker-compose.yml -o ./reports -f html

# Generate Markdown report
composelens report docker-compose.yml -o ./reports -f markdown

# Generate JSON data
composelens report docker-compose.yml -o ./reports -f json
```

### 📊 Stats Command

```bash
# Show statistics
composelens stats docker-compose.yml

# JSON format output
composelens stats docker-compose.yml -f json
```

---

## 💡 Design Philosophy & Roadmap

### 🏗️ Technical Architecture

```
ComposeLens
├── parser/          # YAML parser (zero-dependency implementation)
├── analyzer/        # Intelligent analysis engine
├── security/        # Security scanning engine
├── visualizer/      # Visualization engine
└── cli/             # Command-line interface
```

### 🎯 Design Principles

1. **Zero Dependencies First**: Avoid dependency hell, ensure it runs in any Python environment
2. **Security First**: Built-in security scanning helps developers discover potential risks
3. **Visualization Driven**: A picture is worth a thousand words, make configurations clear at a glance
4. **Developer Friendly**: Clear API design, easy to integrate into CI/CD pipelines

### 📅 Roadmap

**v1.1.0 (Planned)**
- [ ] Support for more Docker Compose version syntax
- [ ] Add Dockerfile analysis functionality
- [ ] Support Kubernetes YAML analysis

**v1.2.0 (Planned)**
- [ ] CI/CD pipeline integration
- [ ] GitHub Actions support
- [ ] SARIF format output

---

## 🤝 Contributing

We welcome all forms of contributions!

### 📝 Submit Issues

- Please use the [Issue template](https://github.com/gitstq/ComposeLens/issues/new) to submit problems
- Include complete reproduction steps and environment information

### 🔧 Submit PRs

1. Fork this repository
2. Create a feature branch: `git checkout -b feature/amazing-feature`
3. Commit changes: `git commit -m 'feat: add amazing feature'`
4. Push branch: `git push origin feature/amazing-feature`
5. Create a Pull Request

### 📋 Commit Convention

Use [Conventional Commits](https://www.conventionalcommits.org/) specification:

- `feat:` New feature
- `fix:` Bug fix
- `docs:` Documentation update
- `refactor:` Code refactoring
- `test:` Test related

---

## 📄 License

This project is open-sourced under the [MIT License](LICENSE).

---

<p align="center">
  Made with ❤️ by ComposeLens Team
</p>
