"""
ComposeLens Visualizer
Docker Compose可视化引擎
"""

import re
from typing import Dict, List, Optional
from pathlib import Path

from .models import ComposeAnalysis, Service, Network, RiskLevel
from .analyzer import ComposeAnalyzer


class ComposeVisualizer:
    """Docker Compose可视化器"""
    
    # 颜色主题
    THEMES = {
        "default": {
            "service": "#4A90D9",
            "service_healthy": "#2ECC71",
            "service_privileged": "#E74C3C",
            "network": "#9B59B6",
            "volume": "#F39C12",
            "edge": "#7F8C8D",
            "text": "#2C3E50",
            "background": "#FFFFFF"
        },
        "dark": {
            "service": "#5DADE2",
            "service_healthy": "#58D68D",
            "service_privileged": "#EC7063",
            "network": "#AF7AC5",
            "volume": "#F5B041",
            "edge": "#ABB2B9",
            "text": "#ECF0F1",
            "background": "#1C2833"
        },
        "github": {
            "service": "#0366D6",
            "service_healthy": "#28A745",
            "service_privileged": "#D73A49",
            "network": "#6F42C1",
            "volume": "#F66A0A",
            "edge": "#959DA5",
            "text": "#24292E",
            "background": "#FFFFFF"
        }
    }
    
    def __init__(self, theme: str = "default"):
        self.theme = self.THEMES.get(theme, self.THEMES["default"])
    
    def generate_mermaid_dependency_graph(self, analysis: ComposeAnalysis, 
                                          direction: str = "TB") -> str:
        """生成Mermaid依赖关系图"""
        lines = []
        lines.append(f"```mermaid")
        lines.append(f"graph {direction}")
        lines.append("")
        
        # 定义样式
        lines.append(f"    %% 样式定义")
        lines.append(f"    classDef service fill:{self.theme['service']},color:#fff,stroke:#333")
        lines.append(f"    classDef healthy fill:{self.theme['service_healthy']},color:#fff,stroke:#333")
        lines.append(f"    classDef privileged fill:{self.theme['service_privileged']},color:#fff,stroke:#333")
        lines.append("")
        
        # 添加服务节点
        lines.append(f"    %% 服务节点")
        for name, service in analysis.services.items():
            safe_name = self._safe_id(name)
            label = f"{name}\\n({service.image or 'build'})"
            
            if service.is_privileged:
                lines.append(f"    {safe_name}[\"{label}\"]:::privileged")
            elif service.has_healthcheck:
                lines.append(f"    {safe_name}[\"{label}\"]:::healthy")
            else:
                lines.append(f"    {safe_name}[\"{label}\"]:::service")
        
        lines.append("")
        
        # 添加依赖关系
        lines.append(f"    %% 依赖关系")
        for name, service in analysis.services.items():
            safe_name = self._safe_id(name)
            for dep in service.depends_on:
                if dep in analysis.services:
                    safe_dep = self._safe_id(dep)
                    lines.append(f"    {safe_dep} --> {safe_name}")
        
        lines.append("```")
        return "\n".join(lines)
    
    def generate_mermaid_network_diagram(self, analysis: ComposeAnalysis) -> str:
        """生成Mermaid网络拓扑图"""
        lines = []
        lines.append("```mermaid")
        lines.append("graph TB")
        lines.append("")
        
        # 定义样式
        lines.append(f"    classDef network fill:{self.theme['network']},color:#fff,stroke:#333")
        lines.append(f"    classDef service fill:{self.theme['service']},color:#fff,stroke:#333")
        lines.append("")
        
        # 添加网络节点
        lines.append("    %% 网络节点")
        for name in analysis.networks:
            safe_name = self._safe_id(f"net_{name}")
            lines.append(f"    {safe_name}[\"🌐 {name}\"]:::network")
        
        lines.append("")
        
        # 添加服务节点和网络连接
        lines.append("    %% 服务与网络连接")
        for svc_name, service in analysis.services.items():
            safe_svc = self._safe_id(svc_name)
            lines.append(f"    {safe_svc}[\"🐳 {svc_name}\"]:::service")
            
            for net_name in service.networks:
                safe_net = self._safe_id(f"net_{net_name}")
                lines.append(f"    {safe_net} --- {safe_svc}")
        
        lines.append("```")
        return "\n".join(lines)
    
    def generate_mermaid_flowchart(self, analysis: ComposeAnalysis) -> str:
        """生成Mermaid服务启动流程图"""
        lines = []
        lines.append("```mermaid")
        lines.append("flowchart LR")
        lines.append("")
        
        # 获取启动顺序
        analyzer = ComposeAnalyzer()
        startup_order = analyzer.get_startup_order(analysis)
        
        # 定义样式
        lines.append(f"    classDef service fill:{self.theme['service']},color:#fff")
        lines.append("")
        
        # 按启动顺序添加节点
        prev_name = None
        for i, name in enumerate(startup_order):
            safe_name = self._safe_id(name)
            service = analysis.services.get(name)
            label = f"{i+1}. {name}"
            
            lines.append(f"    {safe_name}[\"{label}\"]:::service")
            
            if prev_name:
                safe_prev = self._safe_id(prev_name)
                lines.append(f"    {safe_prev} --> {safe_name}")
            
            prev_name = name
        
        lines.append("```")
        return "\n".join(lines)
    
    def generate_plantuml_dependency(self, analysis: ComposeAnalysis) -> str:
        """生成PlantUML依赖关系图"""
        lines = []
        lines.append("@startuml")
        lines.append("")
        lines.append("skinparam componentStyle rectangle")
        lines.append("")
        
        # 定义样式
        lines.append(f"skinparam componentBackgroundColor {self.theme['service']}")
        lines.append(f"skinparam componentBorderColor #333")
        lines.append(f"skinparam componentFontColor #fff")
        lines.append("")
        
        # 添加服务组件
        for name, service in analysis.services.items():
            stereotype = ""
            if service.is_privileged:
                stereotype = "<<privileged>>"
            elif service.has_healthcheck:
                stereotype = "<<healthy>>"
            
            image = service.image or "build"
            lines.append(f'component "{name}\\n({image})" as {self._safe_id(name)} {stereotype}')
        
        lines.append("")
        
        # 添加依赖关系
        for name, service in analysis.services.items():
            for dep in service.depends_on:
                if dep in analysis.services:
                    lines.append(f"{self._safe_id(dep)} --> {self._safe_id(name)}")
        
        lines.append("")
        lines.append("@enduml")
        return "\n".join(lines)
    
    def generate_dot_graph(self, analysis: ComposeAnalysis) -> str:
        """生成DOT格式依赖图"""
        lines = []
        lines.append("digraph ComposeDependency {")
        lines.append("    rankdir=TB;")
        lines.append("    node [shape=box, style=filled];")
        lines.append("")
        
        # 添加服务节点
        for name, service in analysis.services.items():
            safe_name = self._safe_id(name)
            color = self.theme['service']
            
            if service.is_privileged:
                color = self.theme['service_privileged']
            elif service.has_healthcheck:
                color = self.theme['service_healthy']
            
            label = f"{name}\\n({service.image or 'build'})"
            lines.append(f'    {safe_name} [label="{label}", fillcolor="{color}", fontcolor="white"];')
        
        lines.append("")
        
        # 添加依赖关系
        for name, service in analysis.services.items():
            for dep in service.depends_on:
                if dep in analysis.services:
                    lines.append(f"    {self._safe_id(dep)} -> {self._safe_id(name)};")
        
        lines.append("}")
        return "\n".join(lines)
    
    def generate_ascii_diagram(self, analysis: ComposeAnalysis) -> str:
        """生成ASCII艺术依赖图"""
        lines = []
        lines.append("╔══════════════════════════════════════════════════════════════╗")
        lines.append("║              Docker Compose 服务依赖关系图                    ║")
        lines.append("╚══════════════════════════════════════════════════════════════╝")
        lines.append("")
        
        # 构建层级结构
        analyzer = ComposeAnalyzer()
        levels = self._build_dependency_levels(analysis)
        
        for level, services in levels.items():
            indent = "  " * level
            prefix = "├──" if level > 0 else ""
            
            for svc in services:
                service = analysis.services.get(svc)
                status = ""
                if service:
                    if service.is_privileged:
                        status = " ⚠️ [特权]"
                    elif service.has_healthcheck:
                        status = " ✓ [健康检查]"
                
                lines.append(f"{indent}{prefix} 🐳 {svc}{status}")
        
        lines.append("")
        lines.append("图例: 🐳 服务 | ⚠️ 特权模式 | ✓ 健康检查")
        return "\n".join(lines)
    
    def _build_dependency_levels(self, analysis: ComposeAnalysis) -> Dict[int, List[str]]:
        """构建依赖层级"""
        levels = {}
        visited = set()
        
        def get_level(name: str) -> int:
            if name in visited:
                return 0
            visited.add(name)
            
            service = analysis.services.get(name)
            if not service or not service.depends_on:
                return 0
            
            max_dep_level = 0
            for dep in service.depends_on:
                if dep in analysis.services:
                    max_dep_level = max(max_dep_level, get_level(dep) + 1)
            
            return max_dep_level
        
        for name in analysis.services:
            level = get_level(name)
            if level not in levels:
                levels[level] = []
            levels[level].append(name)
            visited.clear()
        
        return levels
    
    def generate_html_report(self, analysis: ComposeAnalysis, title: str = "ComposeLens Report") -> str:
        """生成HTML可视化报告"""
        analyzer = ComposeAnalyzer()
        stats = analyzer.get_service_stats(analysis)
        
        html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title}</title>
    <style>
        :root {{
            --primary: {self.theme['service']};
            --success: {self.theme['service_healthy']};
            --danger: {self.theme['service_privileged']};
            --purple: {self.theme['network']};
            --orange: {self.theme['volume']};
            --text: {self.theme['text']};
            --bg: {self.theme['background']};
        }}
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            background: var(--bg);
            color: var(--text);
            margin: 0;
            padding: 20px;
        }}
        .container {{
            max-width: 1200px;
            margin: 0 auto;
        }}
        .header {{
            text-align: center;
            padding: 20px 0;
            border-bottom: 2px solid var(--primary);
            margin-bottom: 30px;
        }}
        .stats-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }}
        .stat-card {{
            background: linear-gradient(135deg, var(--primary), #2980B9);
            color: white;
            padding: 20px;
            border-radius: 10px;
            text-align: center;
        }}
        .stat-card h3 {{
            margin: 0;
            font-size: 2em;
        }}
        .stat-card p {{
            margin: 5px 0 0;
            opacity: 0.9;
        }}
        .section {{
            background: white;
            border-radius: 10px;
            padding: 20px;
            margin-bottom: 20px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }}
        .section h2 {{
            color: var(--primary);
            border-bottom: 2px solid var(--primary);
            padding-bottom: 10px;
        }}
        .service-list {{
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
            gap: 15px;
        }}
        .service-card {{
            border: 1px solid #ddd;
            border-radius: 8px;
            padding: 15px;
        }}
        .service-card.privileged {{
            border-color: var(--danger);
            background: #FDEDEC;
        }}
        .service-card.healthy {{
            border-color: var(--success);
        }}
        .tag {{
            display: inline-block;
            padding: 2px 8px;
            border-radius: 4px;
            font-size: 0.8em;
            margin-right: 5px;
        }}
        .tag.privileged {{ background: var(--danger); color: white; }}
        .tag.healthy {{ background: var(--success); color: white; }}
        .tag.network {{ background: var(--purple); color: white; }}
        .security-issue {{
            padding: 10px;
            margin: 10px 0;
            border-radius: 5px;
            border-left: 4px solid;
        }}
        .security-issue.critical {{ border-color: var(--danger); background: #FDEDEC; }}
        .security-issue.high {{ border-color: #E67E22; background: #FDF2E9; }}
        .security-issue.medium {{ border-color: #F1C40F; background: #FEF9E7; }}
        .security-issue.low {{ border-color: var(--success); background: #EAFAF1; }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🐳 ComposeLens 分析报告</h1>
            <p>Docker Compose 智能分析与可视化</p>
        </div>
        
        <div class="stats-grid">
            <div class="stat-card">
                <h3>{stats['total_services']}</h3>
                <p>服务总数</p>
            </div>
            <div class="stat-card" style="background: linear-gradient(135deg, var(--purple), #8E44AD);">
                <h3>{stats['total_networks']}</h3>
                <p>网络数量</p>
            </div>
            <div class="stat-card" style="background: linear-gradient(135deg, var(--orange), #D35400);">
                <h3>{stats['total_volumes']}</h3>
                <p>卷数量</p>
            </div>
            <div class="stat-card" style="background: linear-gradient(135deg, var(--danger), #C0392B);">
                <h3>{len([i for i in analysis.security_issues if i.level in (RiskLevel.CRITICAL, RiskLevel.HIGH)])}</h3>
                <p>高风险问题</p>
            </div>
        </div>
        
        <div class="section">
            <h2>📦 服务列表</h2>
            <div class="service-list">
"""
        
        for name, service in analysis.services.items():
            card_class = ""
            tags = []
            
            if service.is_privileged:
                card_class = "privileged"
                tags.append('<span class="tag privileged">⚠️ 特权</span>')
            if service.has_healthcheck:
                card_class = "healthy" if not service.is_privileged else card_class
                tags.append('<span class="tag healthy">✓ 健康检查</span>')
            
            tags_html = "".join(tags)
            
            html += f"""
                <div class="service-card {card_class}">
                    <h3>🐳 {name}</h3>
                    <p><strong>镜像:</strong> {service.image or 'build'}</p>
                    <p><strong>端口:</strong> {len(service.ports)} 个</p>
                    <p><strong>环境变量:</strong> {len(service.environment)} 个</p>
                    {tags_html}
                </div>
"""
        
        html += """
            </div>
        </div>
        
        <div class="section">
            <h2>🔒 安全问题</h2>
"""
        
        if analysis.security_issues:
            for issue in analysis.security_issues:
                level_class = issue.level.value.lower()
                html += f"""
            <div class="security-issue {level_class}">
                <strong>[{issue.level.value.upper()}] {issue.category}</strong>
                <p><strong>服务:</strong> {issue.service}</p>
                <p>{issue.description}</p>
                <p><em>建议: {issue.recommendation}</em></p>
            </div>
"""
        else:
            html += "<p>✅ 未发现安全问题</p>"
        
        html += """
        </div>
    </div>
</body>
</html>
"""
        return html
    
    def generate_json_export(self, analysis: ComposeAnalysis) -> Dict:
        """生成JSON格式导出"""
        analyzer = ComposeAnalyzer()
        
        return {
            "version": analysis.version,
            "statistics": analyzer.get_service_stats(analysis),
            "services": {
                name: {
                    "image": service.image,
                    "has_healthcheck": service.has_healthcheck,
                    "is_privileged": service.is_privileged,
                    "ports": [str(p) for p in service.ports],
                    "volumes": [str(v) for v in service.volumes],
                    "depends_on": service.depends_on,
                    "networks": service.networks,
                    "environment_count": len(service.environment),
                    "secret_count": len([e for e in service.environment if e.is_secret])
                }
                for name, service in analysis.services.items()
            },
            "networks": {
                name: {
                    "driver": network.driver,
                    "external": network.external
                }
                for name, network in analysis.networks.items()
            },
            "volumes": {
                name: {
                    "driver": volume.driver,
                    "external": volume.external
                }
                for name, volume in analysis.volumes.items()
            },
            "security": {
                "total_issues": len(analysis.security_issues),
                "issues": [
                    {
                        "service": issue.service,
                        "level": issue.level.value,
                        "category": issue.category,
                        "description": issue.description,
                        "recommendation": issue.recommendation
                    }
                    for issue in analysis.security_issues
                ]
            },
            "dependency_graph": analyzer.get_dependency_graph(analysis),
            "startup_order": analyzer.get_startup_order(analysis)
        }
    
    def _safe_id(self, name: str) -> str:
        """生成安全的标识符"""
        return re.sub(r'[^a-zA-Z0-9_]', '_', name)
