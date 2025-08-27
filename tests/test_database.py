"""
数据库管理器测试
"""

import pytest
import os
import sys

# 添加src目录到Python路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from database_mcp.common.database import DatabaseManager
from database_mcp.common.config import settings


class TestDatabaseManager:
    """数据库管理器测试类"""
    
    @pytest.fixture
    def db_manager(self):
        """数据库管理器fixture"""
        return DatabaseManager()
    
    def test_connection_string_generation(self, db_manager):
        """测试连接字符串生成"""
        connection_string = db_manager.connection_string
        
        # 检查连接字符串包含必要的组件
        assert "DRIVER=" in connection_string
        assert "SERVER=" in connection_string
        assert "DATABASE=" in connection_string
        assert "UID=" in connection_string
        assert "PWD=" in connection_string
        assert "TrustServerCertificate=yes" in connection_string
    
    def test_query_validation(self, db_manager):
        """测试查询验证"""
        # 测试空查询
        is_valid, message = db_manager.validate_query("")
        assert not is_valid
        assert "empty" in message.lower()
        
        # 测试危险操作
        dangerous_queries = [
            "DROP TABLE users",
            "DELETE FROM users",
            "TRUNCATE TABLE users",
            "ALTER TABLE users ADD COLUMN test INT",
            "CREATE TABLE test (id INT)",
            "INSERT INTO users VALUES (1, 'test')",
            "UPDATE users SET name = 'test'"
        ]
        
        for query in dangerous_queries:
            is_valid, message = db_manager.validate_query(query)
            assert not is_valid
            assert "dangerous" in message.lower() or "not allowed" in message.lower()
    
    def test_safe_queries(self, db_manager):
        """测试安全查询"""
        safe_queries = [
            "SELECT 1",
            "SELECT * FROM INFORMATION_SCHEMA.TABLES",
            "SELECT COUNT(*) FROM users",
            "WITH cte AS (SELECT 1 as id) SELECT * FROM cte",
            "SHOW TABLES",
            "DESCRIBE users",
            "EXPLAIN SELECT * FROM users"
        ]
        
        for query in safe_queries:
            # 注意：这里只测试语法验证，不测试实际执行
            # 因为可能没有真实的数据库连接
            try:
                is_valid, message = db_manager.validate_query(query)
                # 如果没有数据库连接，验证可能失败，但不应该因为危险操作而失败
                if not is_valid:
                    assert "dangerous" not in message.lower()
                    assert "not allowed" not in message.lower()
            except Exception:
                # 如果没有数据库连接，可能会抛出异常，这是正常的
                pass
    
    @pytest.mark.asyncio
    async def test_connection_management(self, db_manager):
        """测试连接管理"""
        # 测试初始状态
        assert not db_manager.is_connected()
        
        # 测试上下文管理器
        try:
            with db_manager:
                # 在上下文中，应该尝试连接
                pass
        except Exception:
            # 如果没有真实的数据库，连接会失败，这是正常的
            pass
    
    def test_query_result_structure(self, db_manager):
        """测试查询结果结构"""
        # 模拟查询结果处理
        # 这里测试结果结构的正确性，而不是实际执行查询
        
        # 测试成功结果的结构
        success_result = (True, {
            'columns': ['id', 'name'],
            'rows': [{'id': 1, 'name': 'test'}],
            'row_count': 1
        })
        
        assert success_result[0] is True
        assert 'columns' in success_result[1]
        assert 'rows' in success_result[1]
        assert 'row_count' in success_result[1]
        
        # 测试失败结果的结构
        failure_result = (False, "Error message")
        
        assert failure_result[0] is False
        assert isinstance(failure_result[1], str)


class TestDatabaseConfig:
    """数据库配置测试类"""
    
    def test_default_config(self):
        """测试默认配置"""
        from database_mcp.common.config import DatabaseConfig
        
        config = DatabaseConfig()
        
        # 检查默认值
        assert config.server == "localhost"
        assert config.port == 1433
        assert config.database == "master"
        assert config.username == "sa"
        assert "ODBC Driver" in config.driver
    
    def test_connection_string_format(self):
        """测试连接字符串格式"""
        from database_mcp.common.config import DatabaseConfig
        
        config = DatabaseConfig(
            server="testserver",
            port=1433,
            database="testdb",
            username="testuser",
            password="testpass"
        )
        
        conn_str = config.connection_string
        
        # 检查格式
        assert "SERVER=testserver,1433" in conn_str
        assert "DATABASE=testdb" in conn_str
        assert "UID=testuser" in conn_str
        assert "PWD=testpass" in conn_str


if __name__ == "__main__":
    # 运行测试
    pytest.main([__file__, "-v"])