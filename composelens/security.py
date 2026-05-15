"""
ComposeLens Security Scanner
Docker Compose安全扫描引擎
"""

import re
from typing import List, Dict, Set
from pathlib import Path

from .models import (
    ComposeAnalysis, Service, SecurityIssue, RiskLevel
)


class SecurityScanner:
    """Docker Compose安全扫描器"""
    
    # 敏感环境变量模式
    SENSITIVE_PATTERNS = [
        (r'password', '密码'),
        (r'secret', '密钥'),
        (r'api_key', 'API密钥'),
        (r'access_key', '访问密钥'),
        (r'private_key', '私钥'),
        (r'token', '令牌'),
        (r'credential', '凭证'),
        (r'auth', '认证信息'),
    ]
    
    # 危险端口
    DANGEROUS_PORTS = {
        22: "SSH",
        23: "Telnet",
        25: "SMTP",
        80: "HTTP",
        443: "HTTPS",
        3306: "MySQL",
        5432: "PostgreSQL",
        6379: "Redis",
        27017: "MongoDB",
        9200: "Elasticsearch",
        5672: "RabbitMQ",
        9042: "Cassandra",
    }
    
    # 危险能力
    DANGEROUS_CAPABILITIES = {
        'SYS_ADMIN': '系统管理权限',
        'NET_ADMIN': '网络管理权限',
        'SYS_PTRACE': '进程跟踪权限',
        'SYS_MODULE': '内核模块加载权限',
        'SYS_RAWIO': '原始I/O权限',
        'SYS_CHROOT': 'chroot权限',
        'SYS_BOOT': '系统启动权限',
        'DAC_OVERRIDE': '文件权限覆盖',
        'DAC_READ_SEARCH': '文件读取搜索权限',
        'LINUX_IMMUTABLE': '文件不可变权限',
        'NET_BROADCAST': '网络广播权限',
        'IPC_LOCK': '内存锁定权限',
        'IPC_OWNER': 'IPC对象所有权',
        'SYSLOG': '系统日志权限',
        'MKNOD': '设备文件创建权限',
    }
    
    # 不安全的镜像标签
    UNSAFE_IMAGE_TAGS = ['latest', 'dev', 'master', 'main', 'stable']
    
    def __init__(self):
        self.issues: List[SecurityIssue] = []
    
    def scan(self, analysis: ComposeAnalysis) -> List[SecurityIssue]:
        """执行完整安全扫描"""
        self.issues = []
        
        # 扫描每个服务
        for name, service in analysis.services.items():
            self._scan_service(name, service, analysis)
        
        # 全局扫描
        self._scan_global(analysis)
        
        # 按风险等级排序
        self.issues.sort(key=lambda x: {
            RiskLevel.CRITICAL: 0,
            RiskLevel.HIGH: 1,
            RiskLevel.MEDIUM: 2,
            RiskLevel.LOW: 3
        }[x.level])
        
        analysis.security_issues.extend(self.issues)
        return self.issues
    
    def _scan_service(self, name: str, service: Service, analysis: ComposeAnalysis) -> None:
        """扫描单个服务"""
        # 检查特权模式
        if service.privileged:
            self.issues.append(SecurityIssue(
                service=name,
                level=RiskLevel.CRITICAL,
                category="privilege",
                description=f"服务 '{name}' 运行在特权模式",
                recommendation="移除 privileged: true，仅添加必要的能力",
                reference="https://docs.docker.com/engine/security/"
            ))
        
        # 检查危险能力
        for cap in service.cap_add:
            if cap.upper() in self.DANGEROUS_CAPABILITIES:
                self.issues.append(SecurityIssue(
                    service=name,
                    level=RiskLevel.HIGH,
                    category="capability",
                    description=f"服务 '{name}' 添加了危险能力: {cap} ({self.DANGEROUS_CAPABILITIES[cap.upper()]})",
                    recommendation=f"评估是否真的需要 {cap} 能力，考虑使用更细粒度的权限控制"
                ))
        
        # 检查敏感环境变量
        for env in service.environment:
            if env.is_secret and env.value is not None:
                self.issues.append(SecurityIssue(
                    service=name,
                    level=RiskLevel.HIGH,
                    category="secret",
                    description=f"服务 '{name}' 的环境变量 '{env.key}' 可能包含敏感信息且以明文存储",
                    recommendation="使用 Docker secrets 或环境变量文件存储敏感信息",
                    reference="https://docs.docker.com/engine/swarm/secrets/"
                ))
        
        # 检查端口暴露
        for port in service.ports:
            if port.host_port > 0:
                if port.host_port in self.DANGEROUS_PORTS:
                    self.issues.append(SecurityIssue(
                        service=name,
                        level=RiskLevel.MEDIUM,
                        category="port",
                        description=f"服务 '{name}' 暴露了敏感端口 {port.host_port} ({self.DANGEROUS_PORTS[port.host_port]})",
                        recommendation="考虑使用反向代理或VPN访问，避免直接暴露敏感端口"
                    ))
                elif port.host_port < 1024:
                    self.issues.append(SecurityIssue(
                        service=name,
                        level=RiskLevel.LOW,
                        category="port",
                        description=f"服务 '{name}' 使用了特权端口 {port.host_port}",
                        recommendation="考虑使用高于1024的端口"
                    ))
        
        # 检查镜像标签
        if service.image:
            self._check_image_tag(name, service.image)
        
        # 检查卷挂载
        for vol in service.volumes:
            if vol.volume_type == "bind":
                if vol.source in ('/', '/etc', '/var', '/usr', '/bin', '/sbin'):
                    self.issues.append(SecurityIssue(
                        service=name,
                        level=RiskLevel.CRITICAL,
                        category="volume",
                        description=f"服务 '{name}' 挂载了系统关键目录: {vol.source}",
                        recommendation="避免挂载系统关键目录，使用更具体的路径"
                    ))
                elif vol.source.startswith('/var/run/docker.sock') or vol.source == '/var/run/docker.sock':
                    self.issues.append(SecurityIssue(
                        service=name,
                        level=RiskLevel.CRITICAL,
                        category="volume",
                        description=f"服务 '{name}' 挂载了Docker socket",
                        recommendation="挂载Docker socket等同于赋予容器root权限，请谨慎使用"
                    ))
        
        # 检查用户配置
        if not service.user and not service.privileged:
            self.issues.append(SecurityIssue(
                service=name,
                level=RiskLevel.LOW,
                category="user",
                description=f"服务 '{name}' 未指定运行用户",
                recommendation="使用 user 指令指定非root用户运行服务",
                reference="https://docs.docker.com/engine/reference/run/#user"
            ))
        
        # 检查健康检查
        if not service.has_healthcheck:
            self.issues.append(SecurityIssue(
                service=name,
                level=RiskLevel.LOW,
                category="health",
                description=f"服务 '{name}' 未配置健康检查",
                recommendation="添加 healthcheck 配置以提高服务可用性"
            ))
        
        # 检查重启策略
        if not service.restart:
            self.issues.append(SecurityIssue(
                service=name,
                level=RiskLevel.LOW,
                category="restart",
                description=f"服务 '{name}' 未配置重启策略",
                recommendation="添加 restart: always 或 restart: unless-stopped 提高服务可靠性"
            ))
        
        # 检查安全选项
        if not service.security_opt and not service.privileged:
            self.issues.append(SecurityIssue(
                service=name,
                level=RiskLevel.INFO if 'INFO' in dir(RiskLevel) else RiskLevel.LOW,
                category="security_opt",
                description=f"服务 '{name}' 未配置安全选项",
                recommendation="考虑添加 no-new-privileges 等安全选项"
            ))
    
    def _check_image_tag(self, service_name: str, image: str) -> None:
        """检查镜像标签安全性"""
        if ':' not in image:
            self.issues.append(SecurityIssue(
                service=service_name,
                level=RiskLevel.MEDIUM,
                category="image",
                description=f"服务 '{service_name}' 的镜像 '{image}' 未指定标签，默认使用 latest",
                recommendation="明确指定镜像标签，避免使用 latest 标签"
            ))
            return
        
        tag = image.split(':')[1]
        if tag in self.UNSAFE_IMAGE_TAGS:
            self.issues.append(SecurityIssue(
                service=service_name,
                level=RiskLevel.MEDIUM,
                category="image",
                description=f"服务 '{service_name}' 使用了不稳定的镜像标签: {tag}",
                recommendation="使用具体的版本号标签，如 '1.0.0' 或 'alpine-3.18'"
            ))
        
        # 检查digest
        if '@sha256:' not in image:
            self.issues.append(SecurityIssue(
                service=service_name,
                level=RiskLevel.LOW,
                category="image",
                description=f"服务 '{service_name}' 的镜像未使用digest锁定",
                recommendation="使用镜像digest确保镜像不可变，如 'image:tag@sha256:xxx'"
            ))
    
    def _scan_global(self, analysis: ComposeAnalysis) -> None:
        """全局安全扫描"""
        # 检查默认网络
        if not analysis.networks or 'default' in analysis.networks:
            self.issues.append(SecurityIssue(
                service="global",
                level=RiskLevel.LOW,
                category="network",
                description="使用默认网络，所有服务在同一网络中",
                recommendation="为不同服务组创建独立的网络，实现网络隔离"
            ))
        
        # 检查外部网络
        for name, network in analysis.networks.items():
            if network.external:
                self.issues.append(SecurityIssue(
                    service="global",
                    level=RiskLevel.LOW,
                    category="network",
                    description=f"网络 '{name}' 是外部网络",
                    recommendation="确保外部网络的安全配置符合要求"
                ))
    
    def get_security_summary(self, analysis: ComposeAnalysis) -> Dict:
        """获取安全摘要"""
        summary = {
            "total_issues": len(analysis.security_issues),
            "by_level": {},
            "by_category": {},
            "critical_services": [],
            "recommendations": []
        }
        
        # 按级别统计
        for issue in analysis.security_issues:
            level = issue.level.value
            summary["by_level"][level] = summary["by_level"].get(level, 0) + 1
        
        # 按类别统计
        for issue in analysis.security_issues:
            summary["by_category"][issue.category] = summary["by_category"].get(issue.category, 0) + 1
        
        # 找出高风险服务
        service_risk = {}
        for issue in analysis.security_issues:
            if issue.service != "global":
                if issue.service not in service_risk:
                    service_risk[issue.service] = 0
                if issue.level in (RiskLevel.CRITICAL, RiskLevel.HIGH):
                    service_risk[issue.service] += 1
        
        summary["critical_services"] = sorted(service_risk.items(), key=lambda x: -x[1])[:5]
        
        # 生成建议
        if summary["by_level"].get("critical", 0) > 0:
            summary["recommendations"].append("立即修复所有严重级别安全问题")
        if summary["by_level"].get("high", 0) > 0:
            summary["recommendations"].append("优先处理高风险安全问题")
        if summary["by_category"].get("secret", 0) > 0:
            summary["recommendations"].append("使用Docker Secrets管理敏感信息")
        if summary["by_category"].get("privilege", 0) > 0:
            summary["recommendations"].append("审查特权模式配置，遵循最小权限原则")
        
        return summary
    
    def generate_security_report(self, analysis: ComposeAnalysis) -> str:
        """生成安全报告"""
        summary = self.get_security_summary(analysis)
        
        report = []
        report.append("# 🔒 Docker Compose 安全分析报告")
        report.append("")
        report.append("## 📊 安全概览")
        report.append("")
        report.append(f"- **总问题数**: {summary['total_issues']}")
        
        for level, count in summary["by_level"].items():
            emoji = {"critical": "🔴", "high": "🟠", "medium": "🟡", "low": "🟢"}.get(level, "⚪")
            report.append(f"- **{emoji} {level.upper()}**: {count}")
        
        report.append("")
        report.append("## 📋 问题详情")
        report.append("")
        
        for issue in analysis.security_issues:
            level_emoji = {
                RiskLevel.CRITICAL: "🔴",
                RiskLevel.HIGH: "🟠",
                RiskLevel.MEDIUM: "🟡",
                RiskLevel.LOW: "🟢"
            }.get(issue.level, "⚪")
            
            report.append(f"### {level_emoji} [{issue.level.value.upper()}] {issue.category}")
            report.append("")
            report.append(f"- **服务**: {issue.service}")
            report.append(f"- **描述**: {issue.description}")
            report.append(f"- **建议**: {issue.recommendation}")
            if issue.reference:
                report.append(f"- **参考**: {issue.reference}")
            report.append("")
        
        if summary["recommendations"]:
            report.append("## 💡 总体建议")
            report.append("")
            for rec in summary["recommendations"]:
                report.append(f"- {rec}")
        
        return "\n".join(report)
