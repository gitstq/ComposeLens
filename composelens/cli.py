"""
ComposeLens CLI
命令行接口
"""

import argparse
import json
import sys
from pathlib import Path
from typing import Optional

from .analyzer import ComposeAnalyzer
from .visualizer import ComposeVisualizer
from .security import SecurityScanner
from .models import RiskLevel


def create_parser() -> argparse.ArgumentParser:
    """创建命令行参数解析器"""
    parser = argparse.ArgumentParser(
        prog="composelens",
        description="🐳 ComposeLens - 轻量级Docker Compose智能分析与可视化引擎",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  composelens analyze docker-compose.yml          # 分析compose文件
  composelens visualize docker-compose.yml        # 生成可视化图表
  composelens security docker-compose.yml         # 安全扫描
  composelens report docker-compose.yml -o report # 生成完整报告
        """
    )
    
    subparsers = parser.add_subparsers(dest="command", help="可用命令")
    
    # analyze 命令
    analyze_parser = subparsers.add_parser("analyze", help="分析Docker Compose配置")
    analyze_parser.add_argument("file", help="Docker Compose文件路径")
    analyze_parser.add_argument("-f", "--format", choices=["text", "json"], 
                                default="text", help="输出格式")
    analyze_parser.add_argument("-v", "--verbose", action="store_true",
                                help="显示详细信息")
    
    # visualize 命令
    viz_parser = subparsers.add_parser("visualize", help="生成可视化图表")
    viz_parser.add_argument("file", help="Docker Compose文件路径")
    viz_parser.add_argument("-t", "--type", 
                           choices=["dependency", "network", "flow", "all"],
                           default="dependency", help="图表类型")
    viz_parser.add_argument("-f", "--format",
                           choices=["mermaid", "plantuml", "dot", "ascii"],
                           default="mermaid", help="输出格式")
    viz_parser.add_argument("-o", "--output", help="输出文件路径")
    viz_parser.add_argument("--theme", choices=["default", "dark", "github"],
                           default="default", help="颜色主题")
    
    # security 命令
    sec_parser = subparsers.add_parser("security", help="安全扫描")
    sec_parser.add_argument("file", help="Docker Compose文件路径")
    sec_parser.add_argument("-l", "--level",
                           choices=["all", "critical", "high", "medium", "low"],
                           default="all", help="显示的风险级别")
    sec_parser.add_argument("-f", "--format", choices=["text", "json"],
                           default="text", help="输出格式")
    sec_parser.add_argument("-o", "--output", help="输出文件路径")
    
    # report 命令
    report_parser = subparsers.add_parser("report", help="生成完整报告")
    report_parser.add_argument("file", help="Docker Compose文件路径")
    report_parser.add_argument("-o", "--output", required=True, help="输出目录")
    report_parser.add_argument("-f", "--format", choices=["html", "markdown", "json"],
                              default="html", help="报告格式")
    report_parser.add_argument("--theme", choices=["default", "dark", "github"],
                              default="default", help="颜色主题")
    
    # stats 命令
    stats_parser = subparsers.add_parser("stats", help="显示统计信息")
    stats_parser.add_argument("file", help="Docker Compose文件路径")
    stats_parser.add_argument("-f", "--format", choices=["text", "json"],
                             default="text", help="输出格式")
    
    # tui 命令
    tui_parser = subparsers.add_parser("tui", help="启动交互式TUI界面")
    tui_parser.add_argument("file", nargs="?", help="Docker Compose文件路径")
    
    return parser


def cmd_analyze(args) -> int:
    """执行analyze命令"""
    try:
        analyzer = ComposeAnalyzer()
        analysis = analyzer.analyze_file(args.file)
        
        # 执行安全扫描
        scanner = SecurityScanner()
        scanner.scan(analysis)
        
        if args.format == "json":
            data = {
                "version": analysis.version,
                "services": list(analysis.services.keys()),
                "networks": list(analysis.networks.keys()),
                "volumes": list(analysis.volumes.keys()),
                "security_issues": len(analysis.security_issues)
            }
            print(json.dumps(data, indent=2, ensure_ascii=False))
        else:
            print("╔══════════════════════════════════════════════════════════════╗")
            print("║              🐳 ComposeLens 分析结果                          ║")
            print("╚══════════════════════════════════════════════════════════════╝")
            print()
            print(f"📄 文件: {args.file}")
            print(f"📌 版本: {analysis.version or '未指定'}")
            print()
            print(f"📊 概览:")
            print(f"   ├── 服务数量: {analysis.service_count}")
            print(f"   ├── 网络数量: {analysis.network_count}")
            print(f"   └── 卷数量: {analysis.volume_count}")
            print()
            
            if args.verbose:
                print("📦 服务详情:")
                for name, service in analysis.services.items():
                    print(f"   ├── {name}")
                    print(f"   │   ├── 镜像: {service.image or 'build'}")
                    print(f"   │   ├── 端口: {len(service.ports)}")
                    print(f"   │   ├── 卷: {len(service.volumes)}")
                    print(f"   │   ├── 环境变量: {len(service.environment)}")
                    print(f"   │   └── 依赖: {', '.join(service.depends_on) or '无'}")
                print()
            
            # 安全摘要
            high_risk = len([i for i in analysis.security_issues 
                           if i.level in (RiskLevel.CRITICAL, RiskLevel.HIGH)])
            if high_risk > 0:
                print(f"⚠️  发现 {high_risk} 个高风险安全问题")
            else:
                print("✅ 未发现高风险安全问题")
        
        return 0
        
    except FileNotFoundError:
        print(f"❌ 错误: 文件不存在 - {args.file}", file=sys.stderr)
        return 1
    except Exception as e:
        print(f"❌ 错误: {e}", file=sys.stderr)
        return 1


def cmd_visualize(args) -> int:
    """执行visualize命令"""
    try:
        analyzer = ComposeAnalyzer()
        analysis = analyzer.analyze_file(args.file)
        
        visualizer = ComposeVisualizer(theme=args.theme)
        
        result = ""
        
        if args.type == "dependency" or args.type == "all":
            if args.format == "mermaid":
                result = visualizer.generate_mermaid_dependency_graph(analysis)
            elif args.format == "plantuml":
                result = visualizer.generate_plantuml_dependency(analysis)
            elif args.format == "dot":
                result = visualizer.generate_dot_graph(analysis)
            elif args.format == "ascii":
                result = visualizer.generate_ascii_diagram(analysis)
        
        elif args.type == "network":
            result = visualizer.generate_mermaid_network_diagram(analysis)
        
        elif args.type == "flow":
            result = visualizer.generate_mermaid_flowchart(analysis)
        
        if args.output:
            Path(args.output).write_text(result, encoding='utf-8')
            print(f"✅ 图表已保存到: {args.output}")
        else:
            print(result)
        
        return 0
        
    except Exception as e:
        print(f"❌ 错误: {e}", file=sys.stderr)
        return 1


def cmd_security(args) -> int:
    """执行security命令"""
    try:
        analyzer = ComposeAnalyzer()
        analysis = analyzer.analyze_file(args.file)
        
        scanner = SecurityScanner()
        issues = scanner.scan(analysis)
        
        # 过滤级别
        if args.level != "all":
            level_map = {
                "critical": RiskLevel.CRITICAL,
                "high": RiskLevel.HIGH,
                "medium": RiskLevel.MEDIUM,
                "low": RiskLevel.LOW
            }
            issues = [i for i in issues if i.level == level_map[args.level]]
        
        if args.format == "json":
            data = {
                "total": len(issues),
                "issues": [
                    {
                        "service": i.service,
                        "level": i.level.value,
                        "category": i.category,
                        "description": i.description,
                        "recommendation": i.recommendation
                    }
                    for i in issues
                ]
            }
            output = json.dumps(data, indent=2, ensure_ascii=False)
        else:
            lines = []
            lines.append("╔══════════════════════════════════════════════════════════════╗")
            lines.append("║              🔒 ComposeLens 安全扫描报告                       ║")
            lines.append("╚══════════════════════════════════════════════════════════════╝")
            lines.append("")
            
            if issues:
                for issue in issues:
                    level_emoji = {
                        RiskLevel.CRITICAL: "🔴",
                        RiskLevel.HIGH: "🟠",
                        RiskLevel.MEDIUM: "🟡",
                        RiskLevel.LOW: "🟢"
                    }.get(issue.level, "⚪")
                    
                    lines.append(f"{level_emoji} [{issue.level.value.upper()}] {issue.category}")
                    lines.append(f"   服务: {issue.service}")
                    lines.append(f"   问题: {issue.description}")
                    lines.append(f"   建议: {issue.recommendation}")
                    lines.append("")
            else:
                lines.append("✅ 未发现安全问题")
            
            output = "\n".join(lines)
        
        if args.output:
            Path(args.output).write_text(output, encoding='utf-8')
            print(f"✅ 报告已保存到: {args.output}")
        else:
            print(output)
        
        return 0
        
    except Exception as e:
        print(f"❌ 错误: {e}", file=sys.stderr)
        return 1


def cmd_report(args) -> int:
    """执行report命令"""
    try:
        analyzer = ComposeAnalyzer()
        analysis = analyzer.analyze_file(args.file)
        
        scanner = SecurityScanner()
        scanner.scan(analysis)
        
        visualizer = ComposeVisualizer(theme=args.theme)
        
        output_dir = Path(args.output)
        output_dir.mkdir(parents=True, exist_ok=True)
        
        if args.format == "html":
            # 生成HTML报告
            html_content = visualizer.generate_html_report(analysis)
            html_file = output_dir / "report.html"
            html_file.write_text(html_content, encoding='utf-8')
            print(f"✅ HTML报告: {html_file}")
            
            # 生成JSON数据
            json_data = visualizer.generate_json_export(analysis)
            json_file = output_dir / "data.json"
            json_file.write_text(json.dumps(json_data, indent=2, ensure_ascii=False), encoding='utf-8')
            print(f"✅ JSON数据: {json_file}")
        
        elif args.format == "markdown":
            # 生成Markdown报告
            md_content = scanner.generate_security_report(analysis)
            md_file = output_dir / "security-report.md"
            md_file.write_text(md_content, encoding='utf-8')
            print(f"✅ 安全报告: {md_file}")
            
            # 生成依赖图
            dep_graph = visualizer.generate_mermaid_dependency_graph(analysis)
            graph_file = output_dir / "dependency-graph.md"
            graph_file.write_text(dep_graph, encoding='utf-8')
            print(f"✅ 依赖图: {graph_file}")
        
        elif args.format == "json":
            json_data = visualizer.generate_json_export(analysis)
            json_file = output_dir / "report.json"
            json_file.write_text(json.dumps(json_data, indent=2, ensure_ascii=False), encoding='utf-8')
            print(f"✅ JSON报告: {json_file}")
        
        return 0
        
    except Exception as e:
        print(f"❌ 错误: {e}", file=sys.stderr)
        return 1


def cmd_stats(args) -> int:
    """执行stats命令"""
    try:
        analyzer = ComposeAnalyzer()
        analysis = analyzer.analyze_file(args.file)
        stats = analyzer.get_service_stats(analysis)
        
        if args.format == "json":
            print(json.dumps(stats, indent=2, ensure_ascii=False))
        else:
            print("╔══════════════════════════════════════════════════════════════╗")
            print("║              📊 ComposeLens 统计信息                          ║")
            print("╚══════════════════════════════════════════════════════════════╝")
            print()
            print(f"📦 服务统计:")
            print(f"   ├── 总服务数: {stats['total_services']}")
            print(f"   ├── 有健康检查: {stats['services_with_healthcheck']}")
            print(f"   ├── 特权服务: {stats['privileged_services']}")
            print(f"   └── 含敏感变量: {stats['services_with_secrets']}")
            print()
            print(f"🌐 网络统计:")
            print(f"   └── 网络数量: {stats['total_networks']}")
            print()
            print(f"💾 存储统计:")
            print(f"   ├── 卷数量: {stats['total_volumes']}")
            print(f"   └── 总端口映射: {stats['total_ports']}")
            print()
            print(f"🔧 配置统计:")
            print(f"   └── 环境变量总数: {stats['total_env_vars']}")
        
        return 0
        
    except Exception as e:
        print(f"❌ 错误: {e}", file=sys.stderr)
        return 1


def cmd_tui(args) -> int:
    """启动TUI界面"""
    print("╔══════════════════════════════════════════════════════════════╗")
    print("║          🐳 ComposeLens TUI Dashboard                         ║")
    print("╚══════════════════════════════════════════════════════════════╝")
    print()
    print("提示: TUI功能需要终端支持，请使用 analyze/visualize/security 命令")
    print()
    
    if args.file:
        print(f"📄 加载文件: {args.file}")
        try:
            analyzer = ComposeAnalyzer()
            analysis = analyzer.analyze_file(args.file)
            print(f"✅ 解析成功: {analysis.service_count} 个服务")
        except Exception as e:
            print(f"❌ 解析失败: {e}")
            return 1
    
    return 0


def main(args=None) -> int:
    """主入口函数"""
    parser = create_parser()
    parsed_args = parser.parse_args(args)
    
    if not parsed_args.command:
        parser.print_help()
        return 0
    
    commands = {
        "analyze": cmd_analyze,
        "visualize": cmd_visualize,
        "security": cmd_security,
        "report": cmd_report,
        "stats": cmd_stats,
        "tui": cmd_tui
    }
    
    handler = commands.get(parsed_args.command)
    if handler:
        return handler(parsed_args)
    
    parser.print_help()
    return 1


if __name__ == "__main__":
    sys.exit(main())
