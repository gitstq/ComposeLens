"""
ComposeLens Parser
Docker Compose YAML解析器
"""

import re
from typing import Dict, List, Optional, Any, Union
from pathlib import Path

from .models import (
    Service, Network, Volume, PortMapping, VolumeMount,
    EnvironmentVariable, HealthCheck, ComposeAnalysis
)


class ComposeParser:
    """Docker Compose YAML解析器"""
    
    # 敏感环境变量关键词
    SECRET_PATTERNS = [
        r'password', r'secret', r'key', r'token', r'api_key',
        r'private', r'credential', r'auth', r'access_key'
    ]
    
    def __init__(self):
        self._yaml = None
    
    def _load_yaml(self, content: str) -> Dict:
        """加载YAML内容（零依赖实现）"""
        result = {}
        lines = content.split('\n')
        stack = [(result, -1)]  # (current_dict, indent_level)
        
        i = 0
        while i < len(lines):
            line = lines[i]
            original_line = line
            stripped = line.strip()
            
            # 跳过空行和注释
            if not stripped or stripped.startswith('#'):
                i += 1
                continue
            
            # 计算缩进
            indent = len(original_line) - len(original_line.lstrip())
            
            # 处理列表项
            if stripped.startswith('- '):
                item_value = stripped[2:].strip()
                
                # 找到当前上下文
                while stack and stack[-1][1] >= indent:
                    stack.pop()
                
                if stack:
                    current_dict, _ = stack[-1]
                else:
                    current_dict = result
                    stack = [(result, -1)]
                
                # 确保当前是列表
                if not isinstance(current_dict, list):
                    # 需要将当前字典转为列表
                    # 找到父级
                    if len(stack) > 1:
                        parent_dict, parent_indent = stack[-2]
                        # 找到当前key
                        for k, v in parent_dict.items():
                            if v is current_dict:
                                parent_dict[k] = []
                                current_dict = parent_dict[k]
                                stack[-1] = (current_dict, stack[-1][1])
                                break
                    else:
                        current_dict = []
                        stack[-1] = (current_dict, stack[-1][1])
                
                # 解析列表项
                if ':' in item_value and not item_value.startswith('"') and not item_value.startswith("'"):
                    # 检查是否是简单的键值对（如环境变量或卷挂载）
                    colon_pos = item_value.index(':')
                    key = item_value[:colon_pos].strip()
                    value = item_value[colon_pos + 1:].strip()
                    
                    # 如果值不包含更多嵌套结构，直接作为字符串处理
                    if value and not any(c in value for c in ['{', '[', '\n']):
                        if isinstance(current_dict, list):
                            # 保持为字符串格式，让后续处理
                            current_dict.append(item_value)
                    else:
                        item_dict = {}
                        if value:
                            item_dict[key] = self._parse_value(value)
                        else:
                            item_dict[key] = {}
                        
                        if isinstance(current_dict, list):
                            current_dict.append(item_dict)
                            stack.append((item_dict, indent))
                else:
                    if isinstance(current_dict, list):
                        current_dict.append(self._parse_value(item_value))
                
                i += 1
                continue
            
            # 处理键值对
            if ':' in stripped:
                colon_pos = stripped.index(':')
                key = stripped[:colon_pos].strip()
                value = stripped[colon_pos + 1:].strip()
                
                # 弹出缩进大于等于当前缩进的上下文
                while stack and stack[-1][1] >= indent:
                    stack.pop()
                
                # 获取当前上下文
                if stack:
                    current_dict, _ = stack[-1]
                else:
                    current_dict = result
                    stack = [(result, -1)]
                
                if isinstance(current_dict, list):
                    # 如果当前是列表，创建字典包装
                    new_dict = {}
                    current_dict.append(new_dict)
                    current_dict = new_dict
                
                if value:
                    current_dict[key] = self._parse_value(value)
                else:
                    current_dict[key] = {}
                    stack.append((current_dict[key], indent))
            
            i += 1
        
        return result
    
    def _parse_value(self, value: str) -> Any:
        """解析YAML值"""
        value = value.strip()
        
        # 移除引号
        if (value.startswith('"') and value.endswith('"')) or \
           (value.startswith("'") and value.endswith("'")):
            return value[1:-1]
        
        # 布尔值
        if value.lower() in ('true', 'yes', 'on'):
            return True
        if value.lower() in ('false', 'no', 'off'):
            return False
        
        # None
        if value.lower() in ('null', '~', ''):
            return None
        
        # 数字
        try:
            if '.' in value:
                return float(value)
            return int(value)
        except ValueError:
            pass
        
        # 列表
        if value.startswith('[') and value.endswith(']'):
            items = value[1:-1].split(',')
            return [self._parse_value(item.strip()) for item in items if item.strip()]
        
        return value
    
    def parse_file(self, file_path: str) -> ComposeAnalysis:
        """解析Docker Compose文件"""
        path = Path(file_path)
        if not path.exists():
            raise FileNotFoundError(f"Compose file not found: {file_path}")
        
        content = path.read_text(encoding='utf-8')
        return self.parse_content(content)
    
    def parse_content(self, content: str) -> ComposeAnalysis:
        """解析Docker Compose内容"""
        data = self._load_yaml(content)
        
        analysis = ComposeAnalysis()
        analysis.version = data.get('version')
        
        # 解析服务
        services_data = data.get('services', {})
        for name, service_data in services_data.items():
            if isinstance(service_data, dict):
                analysis.services[name] = self._parse_service(name, service_data)
        
        # 解析网络
        networks_data = data.get('networks', {})
        for name, network_data in networks_data.items():
            if isinstance(network_data, dict):
                analysis.networks[name] = self._parse_network(name, network_data)
            elif network_data is None or network_data == {}:
                analysis.networks[name] = Network(name=name)
        
        # 解析卷
        volumes_data = data.get('volumes', {})
        for name, volume_data in volumes_data.items():
            if isinstance(volume_data, dict):
                analysis.volumes[name] = self._parse_volume(name, volume_data)
            elif volume_data is None or volume_data == {}:
                analysis.volumes[name] = Volume(name=name)
        
        return analysis
    
    def _parse_service(self, name: str, data: Dict) -> Service:
        """解析服务配置"""
        service = Service(name=name)
        
        service.image = data.get('image')
        service.container_name = data.get('container_name')
        service.restart = data.get('restart')
        service.command = data.get('command')
        service.entrypoint = data.get('entrypoint')
        service.working_dir = data.get('working_dir')
        service.user = data.get('user')
        service.hostname = data.get('hostname')
        service.domainname = data.get('domainname')
        service.privileged = data.get('privileged', False)
        service.deploy = data.get('deploy')
        service.logging = data.get('logging')
        
        # 解析build配置
        if 'build' in data:
            build = data['build']
            if isinstance(build, str):
                service.build = {'context': build}
            elif isinstance(build, dict):
                service.build = build
        
        # 解析端口
        ports = data.get('ports', [])
        for port in ports:
            pm = self._parse_port(port)
            if pm:
                service.ports.append(pm)
        
        # 解析卷
        volumes = data.get('volumes', [])
        for vol in volumes:
            vm = self._parse_volume_mount(vol)
            if vm:
                service.volumes.append(vm)
        
        # 解析环境变量
        env_data = data.get('environment', {})
        if isinstance(env_data, dict):
            for key, value in env_data.items():
                is_secret = self._is_secret_key(key)
                service.environment.append(EnvironmentVariable(
                    key=key, 
                    value=str(value) if value is not None else None,
                    is_secret=is_secret
                ))
        elif isinstance(env_data, list):
            for item in env_data:
                if isinstance(item, str):
                    if '=' in item:
                        key, value = item.split('=', 1)
                    else:
                        key, value = item, None
                    is_secret = self._is_secret_key(key)
                    service.environment.append(EnvironmentVariable(
                        key=key,
                        value=value,
                        is_secret=is_secret
                    ))
        
        # 解析依赖
        depends_on = data.get('depends_on', {})
        if isinstance(depends_on, dict):
            service.depends_on = list(depends_on.keys())
        elif isinstance(depends_on, list):
            service.depends_on = depends_on
        
        # 解析网络
        networks = data.get('networks', {})
        if isinstance(networks, dict):
            service.networks = list(networks.keys())
        elif isinstance(networks, list):
            service.networks = networks
        
        # 解析标签
        labels = data.get('labels', {})
        if isinstance(labels, dict):
            service.labels = labels
        elif isinstance(labels, list):
            for item in labels:
                if isinstance(item, str) and '=' in item:
                    key, value = item.split('=', 1)
                    service.labels[key] = value
        
        # 解析健康检查
        if 'healthcheck' in data:
            hc_data = data['healthcheck']
            if isinstance(hc_data, dict):
                service.healthcheck = HealthCheck(
                    test=hc_data.get('test', []),
                    interval=hc_data.get('interval', '30s'),
                    timeout=hc_data.get('timeout', '30s'),
                    retries=hc_data.get('retries', 3),
                    start_period=hc_data.get('start_period', '0s')
                )
        
        # 解析capabilities
        service.cap_add = data.get('cap_add', [])
        service.cap_drop = data.get('cap_drop', [])
        service.security_opt = data.get('security_opt', [])
        service.ulimits = data.get('ulimits', {})
        service.extra_hosts = data.get('extra_hosts', [])
        service.links = data.get('links', [])
        
        return service
    
    def _parse_port(self, port: Union[str, int, Dict]) -> Optional[PortMapping]:
        """解析端口映射"""
        if isinstance(port, int):
            return PortMapping(host_port=port, container_port=port)
        
        if isinstance(port, str):
            protocol = "tcp"
            if '/' in port:
                port, protocol = port.rsplit('/', 1)
            
            parts = port.split(':')
            if len(parts) == 1:
                return PortMapping(
                    host_port=int(parts[0]),
                    container_port=int(parts[0]),
                    protocol=protocol
                )
            elif len(parts) == 2:
                return PortMapping(
                    host_port=int(parts[0]),
                    container_port=int(parts[1]),
                    protocol=protocol
                )
            elif len(parts) == 3:
                return PortMapping(
                    host_port=int(parts[1]),
                    container_port=int(parts[2]),
                    protocol=protocol
                )
        
        return None
    
    def _parse_volume_mount(self, vol: Union[str, Dict]) -> Optional[VolumeMount]:
        """解析卷挂载"""
        if isinstance(vol, str):
            parts = vol.split(':')
            if len(parts) >= 2:
                source = parts[0]
                target = parts[1]
                mode = parts[2] if len(parts) > 2 else "rw"
                
                volume_type = "volume"
                if source.startswith('/') or source.startswith('./') or source.startswith('~'):
                    volume_type = "bind"
                
                return VolumeMount(
                    source=source,
                    target=target,
                    mode=mode,
                    volume_type=volume_type
                )
        
        return None
    
    def _parse_network(self, name: str, data: Dict) -> Network:
        """解析网络配置"""
        return Network(
            name=name,
            driver=data.get('driver', 'bridge'),
            external=data.get('external', False),
            attachable=data.get('attachable', False),
            enable_ipv6=data.get('enable_ipv6', False),
            ipam=data.get('ipam'),
            labels=data.get('labels', {})
        )
    
    def _parse_volume(self, name: str, data: Dict) -> Volume:
        """解析卷配置"""
        return Volume(
            name=name,
            driver=data.get('driver', 'local'),
            external=data.get('external', False),
            driver_opts=data.get('driver_opts', {}),
            labels=data.get('labels', {})
        )
    
    def _is_secret_key(self, key: str) -> bool:
        """检查是否是敏感键名"""
        key_lower = key.lower()
        for pattern in self.SECRET_PATTERNS:
            if re.search(pattern, key_lower):
                return True
        return False
