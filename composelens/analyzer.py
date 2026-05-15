"""
ComposeLens Analyzer
Docker Compose智能分析引擎
"""

from typing import Dict, List, Set, Tuple, Optional
from collections import defaultdict
from pathlib import Path

from .models import (
    ComposeAnalysis, Service, Network, Volume,
    SecurityIssue, RiskLevel, ServiceStatus
)
from .parser import ComposeParser


class ComposeAnalyzer:
    """Docker Compose智能分析器"""
    
    def __init__(self):
        self.parser = ComposeParser()
    
    def analyze_file(self, file_path: str) -> ComposeAnalysis:
        """分析Docker Compose文件"""
        analysis = self.parser.parse_file(file_path)
        self._analyze_dependencies(analysis)
        self._analyze_networks(analysis)
        self._analyze_volumes(analysis)
        return analysis
    
    def analyze_content(self, content: str) -> ComposeAnalysis:
        """分析Docker Compose内容"""
        analysis = self.parser.parse_content(content)
        self._analyze_dependencies(analysis)
        self._analyze_networks(analysis)
        self._analyze_volumes(analysis)
        return analysis
    
    def _analyze_dependencies(self, analysis: ComposeAnalysis) -> None:
        """分析服务依赖关系"""
        # 检测循环依赖
        for service_name in analysis.services:
            cycle = self._detect_cycle(analysis, service_name)
            if cycle:
                analysis.security_issues.append(SecurityIssue(
                    service=service_name,
                    level=RiskLevel.HIGH,
                    category="dependency",
                    description=f"检测到循环依赖: {' -> '.join(cycle)}",
                    recommendation="移除循环依赖，重构服务架构"
                ))
    
    def _detect_cycle(self, analysis: ComposeAnalysis, start: str) -> Optional[List[str]]:
        """检测循环依赖"""
        visited = set()
        path = []
        
        def dfs(node: str) -> Optional[List[str]]:
            if node in path:
                cycle_start = path.index(node)
                return path[cycle_start:] + [node]
            
            if node in visited:
                return None
            
            visited.add(node)
            path.append(node)
            
            service = analysis.services.get(node)
            if service:
                for dep in service.depends_on:
                    result = dfs(dep)
                    if result:
                        return result
            
            path.pop()
            return None
        
        return dfs(start)
    
    def _analyze_networks(self, analysis: ComposeAnalysis) -> None:
        """分析网络配置"""
        # 检查服务网络连接
        for name, service in analysis.services.items():
            if not service.networks:
                # 服务未指定网络，使用默认网络
                if 'default' not in analysis.networks:
                    analysis.networks['default'] = Network(name='default')
    
    def _analyze_volumes(self, analysis: ComposeAnalysis) -> None:
        """分析卷配置"""
        # 检查卷使用情况
        used_volumes = set()
        for service in analysis.services.values():
            for vol in service.volumes:
                if vol.volume_type == "volume":
                    used_volumes.add(vol.source)
        
        # 检查未使用的命名卷
        for vol_name in analysis.volumes:
            if vol_name not in used_volumes:
                analysis.security_issues.append(SecurityIssue(
                    service="global",
                    level=RiskLevel.LOW,
                    category="volume",
                    description=f"命名卷 '{vol_name}' 已定义但未被任何服务使用",
                    recommendation="移除未使用的卷定义，或将其添加到服务配置中"
                ))
    
    def get_service_stats(self, analysis: ComposeAnalysis) -> Dict:
        """获取服务统计信息"""
        stats = {
            "total_services": analysis.service_count,
            "total_networks": analysis.network_count,
            "total_volumes": analysis.volume_count,
            "services_with_healthcheck": 0,
            "privileged_services": 0,
            "services_with_secrets": 0,
            "total_ports": 0,
            "total_env_vars": 0,
            "images": set(),
            "network_usage": defaultdict(int),
        }
        
        for name, service in analysis.services.items():
            if service.has_healthcheck:
                stats["services_with_healthcheck"] += 1
            
            if service.is_privileged:
                stats["privileged_services"] += 1
            
            if any(env.is_secret for env in service.environment):
                stats["services_with_secrets"] += 1
            
            stats["total_ports"] += len(service.ports)
            stats["total_env_vars"] += len(service.environment)
            
            if service.image:
                stats["images"].add(service.image)
            
            for network in service.networks:
                stats["network_usage"][network] += 1
        
        stats["images"] = list(stats["images"])
        stats["network_usage"] = dict(stats["network_usage"])
        
        return stats
    
    def get_dependency_graph(self, analysis: ComposeAnalysis) -> Dict:
        """获取依赖关系图数据"""
        nodes = []
        edges = []
        
        for name, service in analysis.services.items():
            nodes.append({
                "id": name,
                "label": name,
                "image": service.image or "build",
                "has_healthcheck": service.has_healthcheck,
                "is_privileged": service.is_privileged
            })
            
            for dep in service.depends_on:
                edges.append({
                    "source": dep,
                    "target": name,
                    "type": "depends_on"
                })
        
        return {"nodes": nodes, "edges": edges}
    
    def get_network_topology(self, analysis: ComposeAnalysis) -> Dict:
        """获取网络拓扑数据"""
        topology = {
            "networks": [],
            "connections": []
        }
        
        for net_name, network in analysis.networks.items():
            topology["networks"].append({
                "id": net_name,
                "label": net_name,
                "driver": network.driver,
                "external": network.external
            })
        
        for svc_name, service in analysis.services.items():
            for net_name in service.networks:
                topology["connections"].append({
                    "service": svc_name,
                    "network": net_name
                })
        
        return topology
    
    def get_port_matrix(self, analysis: ComposeAnalysis) -> List[Dict]:
        """获取端口映射矩阵"""
        matrix = []
        
        for svc_name, service in analysis.services.items():
            for port in service.ports:
                matrix.append({
                    "service": svc_name,
                    "host_port": port.host_port,
                    "container_port": port.container_port,
                    "protocol": port.protocol,
                    "exposure": "public" if port.host_port > 0 else "internal"
                })
        
        # 检测端口冲突
        port_usage = defaultdict(list)
        for item in matrix:
            if item["host_port"] > 0:
                port_usage[item["host_port"]].append(item["service"])
        
        for port, services in port_usage.items():
            if len(services) > 1:
                analysis.security_issues.append(SecurityIssue(
                    service=", ".join(services),
                    level=RiskLevel.HIGH,
                    category="port",
                    description=f"端口冲突: 多个服务映射到主机端口 {port}",
                    recommendation="修改端口映射，确保每个主机端口只被一个服务使用"
                ))
        
        return matrix
    
    def get_volume_usage(self, analysis: ComposeAnalysis) -> List[Dict]:
        """获取卷使用情况"""
        usage = []
        
        for svc_name, service in analysis.services.items():
            for vol in service.volumes:
                usage.append({
                    "service": svc_name,
                    "source": vol.source,
                    "target": vol.target,
                    "mode": vol.mode,
                    "type": vol.volume_type
                })
        
        return usage
    
    def get_environment_summary(self, analysis: ComposeAnalysis) -> List[Dict]:
        """获取环境变量摘要"""
        summary = []
        
        for svc_name, service in analysis.services.items():
            for env in service.environment:
                summary.append({
                    "service": svc_name,
                    "key": env.key,
                    "has_value": env.value is not None,
                    "is_secret": env.is_secret
                })
        
        return summary
    
    def validate_compose(self, analysis: ComposeAnalysis) -> List[Dict]:
        """验证Compose配置"""
        issues = []
        
        # 检查服务是否都有镜像或构建配置
        for name, service in analysis.services.items():
            if not service.image and not service.build:
                issues.append({
                    "service": name,
                    "level": "error",
                    "message": f"服务 '{name}' 缺少 image 或 build 配置"
                })
        
        # 检查依赖是否存在
        for name, service in analysis.services.items():
            for dep in service.depends_on:
                if dep not in analysis.services:
                    issues.append({
                        "service": name,
                        "level": "error",
                        "message": f"服务 '{name}' 依赖的服务 '{dep}' 不存在"
                    })
        
        # 检查网络引用是否存在
        for name, service in analysis.services.items():
            for net in service.networks:
                if net != "default" and net not in analysis.networks:
                    issues.append({
                        "service": name,
                        "level": "warning",
                        "message": f"服务 '{name}' 引用的网络 '{net}' 未定义"
                    })
        
        return issues
    
    def get_startup_order(self, analysis: ComposeAnalysis) -> List[str]:
        """获取服务启动顺序（拓扑排序）"""
        in_degree = defaultdict(int)
        graph = defaultdict(list)
        
        # 构建依赖图
        for name, service in analysis.services.items():
            if name not in in_degree:
                in_degree[name] = 0
            for dep in service.depends_on:
                if dep in analysis.services:
                    graph[dep].append(name)
                    in_degree[name] += 1
        
        # 拓扑排序
        queue = [name for name, degree in in_degree.items() if degree == 0]
        order = []
        
        while queue:
            node = queue.pop(0)
            order.append(node)
            
            for neighbor in graph[node]:
                in_degree[neighbor] -= 1
                if in_degree[neighbor] == 0:
                    queue.append(neighbor)
        
        return order
