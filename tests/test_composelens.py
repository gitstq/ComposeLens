"""
ComposeLens Tests
测试套件
"""

import pytest
from composelens.parser import ComposeParser
from composelens.analyzer import ComposeAnalyzer
from composelens.security import SecurityScanner
from composelens.visualizer import ComposeVisualizer
from composelens.models import RiskLevel


class TestParser:
    """解析器测试"""
    
    def test_parse_simple_service(self):
        """测试解析简单服务"""
        content = """
version: '3.8'
services:
  web:
    image: nginx:latest
    ports:
      - "80:80"
"""
        parser = ComposeParser()
        analysis = parser.parse_content(content)
        
        assert analysis.version == "3.8"
        assert "web" in analysis.services
        assert analysis.services["web"].image == "nginx:latest"
        assert len(analysis.services["web"].ports) == 1
    
    def test_parse_service_with_dependencies(self):
        """测试解析带依赖的服务"""
        content = """
services:
  app:
    image: myapp
    depends_on:
      - db
      - redis
  db:
    image: postgres
  redis:
    image: redis
"""
        parser = ComposeParser()
        analysis = parser.parse_content(content)
        
        assert "app" in analysis.services
        assert set(analysis.services["app"].depends_on) == {"db", "redis"}
    
    def test_parse_networks(self):
        """测试解析网络配置"""
        content = """
services:
  web:
    image: nginx
    networks:
      - frontend
networks:
  frontend:
    driver: bridge
"""
        parser = ComposeParser()
        analysis = parser.parse_content(content)
        
        assert "frontend" in analysis.networks
        assert analysis.networks["frontend"].driver == "bridge"
    
    def test_parse_volumes(self):
        """测试解析卷配置"""
        content = """
services:
  db:
    image: postgres
    volumes:
      - db_data:/var/lib/postgresql/data
volumes:
  db_data:
    driver: local
"""
        parser = ComposeParser()
        analysis = parser.parse_content(content)
        
        assert "db_data" in analysis.volumes
        assert len(analysis.services["db"].volumes) == 1


class TestAnalyzer:
    """分析器测试"""
    
    def test_get_service_stats(self):
        """测试获取服务统计"""
        content = """
services:
  web:
    image: nginx
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost"]
  db:
    image: postgres
    privileged: true
"""
        analyzer = ComposeAnalyzer()
        analysis = analyzer.analyze_content(content)
        stats = analyzer.get_service_stats(analysis)
        
        assert stats["total_services"] == 2
        assert stats["services_with_healthcheck"] == 1
        assert stats["privileged_services"] == 1
    
    def test_get_startup_order(self):
        """测试获取启动顺序"""
        content = """
services:
  app:
    image: myapp
    depends_on:
      - db
  db:
    image: postgres
  redis:
    image: redis
"""
        analyzer = ComposeAnalyzer()
        analysis = analyzer.analyze_content(content)
        order = analyzer.get_startup_order(analysis)
        
        # db和redis应该在app之前
        assert order.index("db") < order.index("app")
        assert order.index("redis") < order.index("app")
    
    def test_detect_cycle(self):
        """测试检测循环依赖"""
        content = """
services:
  a:
    image: a
    depends_on:
      - b
  b:
    image: b
    depends_on:
      - c
  c:
    image: c
    depends_on:
      - a
"""
        analyzer = ComposeAnalyzer()
        analysis = analyzer.analyze_content(content)
        
        # 应该检测到循环依赖
        cycle_issues = [i for i in analysis.security_issues if i.category == "dependency"]
        assert len(cycle_issues) > 0


class TestSecurityScanner:
    """安全扫描器测试"""
    
    def test_detect_privileged(self):
        """测试检测特权模式"""
        content = """
services:
  web:
    image: nginx
    privileged: true
"""
        analyzer = ComposeAnalyzer()
        analysis = analyzer.analyze_content(content)
        scanner = SecurityScanner()
        issues = scanner.scan(analysis)
        
        privileged_issues = [i for i in issues if i.category == "privilege"]
        assert len(privileged_issues) > 0
        assert privileged_issues[0].level == RiskLevel.CRITICAL
    
    def test_detect_dangerous_ports(self):
        """测试检测危险端口"""
        content = """
services:
  db:
    image: postgres
    ports:
      - "5432:5432"
"""
        analyzer = ComposeAnalyzer()
        analysis = analyzer.analyze_content(content)
        scanner = SecurityScanner()
        issues = scanner.scan(analysis)
        
        port_issues = [i for i in issues if i.category == "port"]
        assert len(port_issues) > 0
    
    def test_detect_secrets_in_env(self):
        """测试检测环境变量中的敏感信息"""
        content = """
services:
  app:
    image: myapp
    environment:
      - DATABASE_PASSWORD=secret123
"""
        analyzer = ComposeAnalyzer()
        analysis = analyzer.analyze_content(content)
        scanner = SecurityScanner()
        issues = scanner.scan(analysis)
        
        secret_issues = [i for i in issues if i.category == "secret"]
        assert len(secret_issues) > 0
    
    def test_detect_latest_tag(self):
        """测试检测latest标签"""
        content = """
services:
  web:
    image: nginx:latest
"""
        analyzer = ComposeAnalyzer()
        analysis = analyzer.analyze_content(content)
        scanner = SecurityScanner()
        issues = scanner.scan(analysis)
        
        image_issues = [i for i in issues if i.category == "image"]
        assert len(image_issues) > 0


class TestVisualizer:
    """可视化器测试"""
    
    def test_generate_mermaid_dependency_graph(self):
        """测试生成Mermaid依赖图"""
        content = """
services:
  app:
    image: myapp
    depends_on:
      - db
  db:
    image: postgres
"""
        analyzer = ComposeAnalyzer()
        analysis = analyzer.analyze_content(content)
        visualizer = ComposeVisualizer()
        
        graph = visualizer.generate_mermaid_dependency_graph(analysis)
        
        assert "```mermaid" in graph
        assert "app" in graph
        assert "db" in graph
    
    def test_generate_html_report(self):
        """测试生成HTML报告"""
        content = """
services:
  web:
    image: nginx
"""
        analyzer = ComposeAnalyzer()
        analysis = analyzer.analyze_content(content)
        visualizer = ComposeVisualizer()
        
        html = visualizer.generate_html_report(analysis)
        
        assert "<!DOCTYPE html>" in html
        assert "web" in html
    
    def test_generate_json_export(self):
        """测试生成JSON导出"""
        content = """
services:
  web:
    image: nginx
    ports:
      - "80:80"
"""
        analyzer = ComposeAnalyzer()
        analysis = analyzer.analyze_content(content)
        visualizer = ComposeVisualizer()
        
        data = visualizer.generate_json_export(analysis)
        
        assert "services" in data
        assert "web" in data["services"]
        assert data["services"]["web"]["image"] == "nginx"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
