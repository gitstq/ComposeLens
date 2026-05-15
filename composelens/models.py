"""
ComposeLens Core Models
核心数据模型定义
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any
from enum import Enum


class ServiceStatus(Enum):
    """服务状态枚举"""
    RUNNING = "running"
    STOPPED = "stopped"
    UNKNOWN = "unknown"


class RiskLevel(Enum):
    """风险等级枚举"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


@dataclass
class PortMapping:
    """端口映射模型"""
    host_port: int
    container_port: int
    protocol: str = "tcp"
    
    def __str__(self) -> str:
        return f"{self.host_port}:{self.container_port}/{self.protocol}"


@dataclass
class VolumeMount:
    """卷挂载模型"""
    source: str
    target: str
    mode: str = "rw"
    volume_type: str = "bind"
    
    def __str__(self) -> str:
        return f"{self.source}:{self.target}:{self.mode}"


@dataclass
class EnvironmentVariable:
    """环境变量模型"""
    key: str
    value: Optional[str] = None
    is_secret: bool = False
    
    def __str__(self) -> str:
        if self.is_secret:
            return f"{self.key}=***"
        return f"{self.key}={self.value or ''}"


@dataclass
class HealthCheck:
    """健康检查模型"""
    test: List[str] = field(default_factory=list)
    interval: str = "30s"
    timeout: str = "30s"
    retries: int = 3
    start_period: str = "0s"


@dataclass
class Service:
    """Docker Compose服务模型"""
    name: str
    image: Optional[str] = None
    build: Optional[Dict[str, Any]] = None
    container_name: Optional[str] = None
    ports: List[PortMapping] = field(default_factory=list)
    volumes: List[VolumeMount] = field(default_factory=list)
    environment: List[EnvironmentVariable] = field(default_factory=list)
    depends_on: List[str] = field(default_factory=list)
    networks: List[str] = field(default_factory=list)
    labels: Dict[str, str] = field(default_factory=dict)
    healthcheck: Optional[HealthCheck] = None
    restart: Optional[str] = None
    command: Optional[str] = None
    entrypoint: Optional[str] = None
    working_dir: Optional[str] = None
    user: Optional[str] = None
    hostname: Optional[str] = None
    domainname: Optional[str] = None
    privileged: bool = False
    cap_add: List[str] = field(default_factory=list)
    cap_drop: List[str] = field(default_factory=list)
    security_opt: List[str] = field(default_factory=list)
    ulimits: Dict[str, Any] = field(default_factory=dict)
    deploy: Optional[Dict[str, Any]] = None
    extra_hosts: List[str] = field(default_factory=list)
    links: List[str] = field(default_factory=list)
    logging: Optional[Dict[str, Any]] = None
    
    @property
    def has_healthcheck(self) -> bool:
        return self.healthcheck is not None
    
    @property
    def is_privileged(self) -> bool:
        return self.privileged or len(self.cap_add) > 0


@dataclass
class Network:
    """Docker Compose网络模型"""
    name: str
    driver: str = "bridge"
    external: bool = False
    attachable: bool = False
    enable_ipv6: bool = False
    ipam: Optional[Dict[str, Any]] = None
    labels: Dict[str, str] = field(default_factory=dict)


@dataclass
class Volume:
    """Docker Compose卷模型"""
    name: str
    driver: str = "local"
    external: bool = False
    driver_opts: Dict[str, str] = field(default_factory=dict)
    labels: Dict[str, str] = field(default_factory=dict)


@dataclass
class SecurityIssue:
    """安全问题模型"""
    service: str
    level: RiskLevel
    category: str
    description: str
    recommendation: str
    reference: Optional[str] = None


@dataclass
class ComposeAnalysis:
    """Docker Compose分析结果模型"""
    version: Optional[str] = None
    services: Dict[str, Service] = field(default_factory=dict)
    networks: Dict[str, Network] = field(default_factory=dict)
    volumes: Dict[str, Volume] = field(default_factory=dict)
    security_issues: List[SecurityIssue] = field(default_factory=list)
    
    @property
    def service_count(self) -> int:
        return len(self.services)
    
    @property
    def network_count(self) -> int:
        return len(self.networks)
    
    @property
    def volume_count(self) -> int:
        return len(self.volumes)
    
    @property
    def high_risk_count(self) -> int:
        return len([i for i in self.security_issues if i.level in (RiskLevel.HIGH, RiskLevel.CRITICAL)])
    
    def get_service_dependencies(self, service_name: str) -> List[str]:
        """获取服务的所有依赖（包括传递依赖）"""
        visited = set()
        deps = []
        
        def _collect_deps(name: str):
            if name in visited:
                return
            visited.add(name)
            service = self.services.get(name)
            if service:
                for dep in service.depends_on:
                    if dep not in deps:
                        deps.append(dep)
                    _collect_deps(dep)
        
        _collect_deps(service_name)
        return deps
    
    def get_dependents(self, service_name: str) -> List[str]:
        """获取依赖此服务的所有服务"""
        dependents = []
        for name, service in self.services.items():
            if service_name in service.depends_on:
                dependents.append(name)
        return dependents
