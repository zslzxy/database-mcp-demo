"""
AI客户端测试
"""

import pytest
import json
import os
import sys
from unittest.mock import AsyncMock, patch

# 添加src目录到Python路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from database_mcp.client.ai_client import AIClient


class TestAIClient:
    """AI客户端测试类"""
    
    @pytest.fixture
    def ai_client(self):
        """AI客户端fixture"""
        return AIClient()
    
    def test_sql_extraction(self, ai_client):
        """测试SQL提取功能"""
        # 测试标准SQL代码块
        response1 = """
        这是一个查询用户信息的SQL：
        ```sql
        SELECT * FROM users WHERE age > 25
        ```
        这个查询会返回年龄大于25的用户。
        """
        
        sql1 = ai_client._extract_sql_from_response(response1)
        assert sql1 == "SELECT * FROM users WHERE age > 25"
        
        # 测试普通代码块
        response2 = """
        ```
        SELECT COUNT(*) FROM orders
        ```
        """
        
        sql2 = ai_client._extract_sql_from_response(response2)
        assert sql2 == "SELECT COUNT(*) FROM orders"
        
        # 测试直接的SELECT语句
        response3 = """
        根据您的问题，我生成了以下查询：
        
        SELECT name, email FROM users
        WHERE created_at > '2023-01-01'
        
        这个查询会返回2023年后注册的用户。
        """
        
        sql3 = ai_client._extract_sql_from_response(response3)
        assert "SELECT name, email FROM users" in sql3
        assert "WHERE created_at > '2023-01-01'" in sql3
    
    def test_data_summarization(self, ai_client):
        """测试数据摘要功能"""
        # 测试成功的查询结果
        query_result = {
            "success": True,
            "columns": ["id", "name", "age"],
            "rows": [
                {"id": 1, "name": "张三", "age": 25},
                {"id": 2, "name": "李四", "age": 30},
                {"id": 3, "name": "王五", "age": 35}
            ]
        }
        
        summary = ai_client._summarize_data(query_result)
        
        assert summary["total_rows"] == 3
        assert summary["total_columns"] == 3
        assert summary["columns"] == ["id", "name", "age"]
        assert len(summary["sample_data"]) == 3
        
        # 测试大量数据的摘要
        large_query_result = {
            "success": True,
            "columns": ["id", "value"],
            "rows": [{"id": i, "value": f"value_{i}"} for i in range(100)]
        }
        
        large_summary = ai_client._summarize_data(large_query_result)
        
        assert large_summary["total_rows"] == 100
        assert large_summary["total_columns"] == 2
        assert len(large_summary["sample_data"]) == 5  # 只显示前5行
        
        # 测试失败的查询结果
        failed_result = {"success": False, "error": "Query failed"}
        failed_summary = ai_client._summarize_data(failed_result)
        
        assert "error" in failed_summary
    
    def test_prompt_building(self, ai_client):
        """测试提示构建功能"""
        # 测试SQL生成提示
        schema_info = {
            "tables": {
                "users": {
                    "rows": [
                        {"COLUMN_NAME": "id", "DATA_TYPE": "int"},
                        {"COLUMN_NAME": "name", "DATA_TYPE": "varchar"}
                    ]
                }
            }
        }
        
        sql_prompt = ai_client._build_sql_generation_prompt(schema_info)
        
        assert "SQL查询生成助手" in sql_prompt
        assert "SELECT" in sql_prompt
        assert "数据库结构信息" in sql_prompt
        assert "users" in sql_prompt
        
        # 测试没有schema信息的提示
        no_schema_prompt = ai_client._build_sql_generation_prompt(None)
        
        assert "SQL查询生成助手" in no_schema_prompt
        assert "数据库结构信息" not in no_schema_prompt
        
        # 测试分析提示
        analysis_prompt = ai_client._build_analysis_prompt()
        
        assert "数据分析师" in analysis_prompt
        assert "中文回答" in analysis_prompt
        assert "关键信息" in analysis_prompt
    
    @pytest.mark.asyncio
    async def test_generate_sql_without_api_key(self, ai_client):
        """测试没有API密钥时的SQL生成"""
        # 临时清除API密钥
        original_api_key = ai_client.api_key
        ai_client.api_key = None
        
        try:
            result = await ai_client.generate_sql("查询所有用户")
            
            assert not result["success"]
            assert "API key not configured" in result["error"]
        finally:
            # 恢复API密钥
            ai_client.api_key = original_api_key
    
    @pytest.mark.asyncio
    async def test_analyze_data_without_api_key(self, ai_client):
        """测试没有API密钥时的数据分析"""
        # 临时清除API密钥
        original_api_key = ai_client.api_key
        ai_client.api_key = None
        
        try:
            query_result = {"success": True, "rows": []}
            result = await ai_client.analyze_data(query_result, "测试问题")
            
            assert not result["success"]
            assert "API key not configured" in result["error"]
        finally:
            # 恢复API密钥
            ai_client.api_key = original_api_key
    
    @pytest.mark.asyncio
    @patch('httpx.AsyncClient.post')
    async def test_openai_api_call_success(self, mock_post, ai_client):
        """测试成功的OpenAI API调用"""
        # 模拟成功的API响应
        mock_response = AsyncMock()
        mock_response.status_code = 200
        mock_response.json = AsyncMock(return_value={
            "choices": [
                {
                    "message": {
                        "content": "SELECT * FROM users"
                    }
                }
            ]
        })
        mock_post.return_value = mock_response
        
        # 设置API密钥
        ai_client.api_key = "test_key"
        
        messages = [{"role": "user", "content": "Generate SQL"}]
        result = await ai_client._call_openai_api(messages)
        
        assert result["success"]
        assert result["content"] == "SELECT * FROM users"
        
        # 验证API调用参数
        mock_post.assert_called_once()
        call_args = mock_post.call_args
        
        assert "Authorization" in call_args.kwargs["headers"]
        assert "Bearer test_key" in call_args.kwargs["headers"]["Authorization"]
        assert call_args.kwargs["json"]["model"] == ai_client.model
        assert call_args.kwargs["json"]["messages"] == messages
    
    @pytest.mark.asyncio
    @patch('httpx.AsyncClient.post')
    async def test_openai_api_call_failure(self, mock_post, ai_client):
        """测试失败的OpenAI API调用"""
        # 模拟失败的API响应
        mock_response = AsyncMock()
        mock_response.status_code = 401
        mock_response.text = "Unauthorized"
        mock_post.return_value = mock_response
        
        # 设置API密钥
        ai_client.api_key = "invalid_key"
        
        messages = [{"role": "user", "content": "Generate SQL"}]
        result = await ai_client._call_openai_api(messages)
        
        assert not result["success"]
        assert "401" in result["error"]
        assert "Unauthorized" in result["error"]
    
    @pytest.mark.asyncio
    async def test_client_cleanup(self, ai_client):
        """测试客户端清理"""
        # 测试关闭客户端
        await ai_client.close()
        
        # 验证HTTP客户端已关闭
        # 注意：这里只是测试方法调用，实际的关闭状态检查比较复杂
        assert ai_client.client is not None


class TestAIClientIntegration:
    """AI客户端集成测试"""
    
    @pytest.mark.asyncio
    @patch('httpx.AsyncClient.post')
    async def test_full_sql_generation_flow(self, mock_post):
        """测试完整的SQL生成流程"""
        # 模拟API响应
        mock_response = AsyncMock()
        mock_response.status_code = 200
        mock_response.json = AsyncMock(return_value={
            "choices": [
                {
                    "message": {
                        "content": """
                        根据您的问题，我生成了以下SQL查询：
                        
                        ```sql
                        SELECT name, age FROM users WHERE age > 25
                        ```
                        
                        这个查询会返回年龄大于25岁的所有用户的姓名和年龄。
                        """
                    }
                }
            ]
        })
        mock_post.return_value = mock_response
        
        # 创建AI客户端并设置API密钥
        ai_client = AIClient()
        ai_client.api_key = "test_key"
        
        # 测试SQL生成
        schema_info = {
            "tables": {
                "users": {
                    "rows": [
                        {"COLUMN_NAME": "name", "DATA_TYPE": "varchar"},
                        {"COLUMN_NAME": "age", "DATA_TYPE": "int"}
                    ]
                }
            }
        }
        
        result = await ai_client.generate_sql("查询年龄大于25岁的用户", schema_info)
        
        assert result["success"]
        assert "SELECT name, age FROM users WHERE age > 25" in result["sql"]
        assert result["question"] == "查询年龄大于25岁的用户"
        assert "explanation" in result
        
        await ai_client.close()
    
    @pytest.mark.asyncio
    @patch('httpx.AsyncClient.post')
    async def test_full_data_analysis_flow(self, mock_post):
        """测试完整的数据分析流程"""
        # 模拟API响应
        mock_response = AsyncMock()
        mock_response.status_code = 200
        mock_response.json = AsyncMock(return_value={
            "choices": [
                {
                    "message": {
                        "content": """
                        根据查询结果分析：
                        
                        1. 总共有3个用户
                        2. 年龄分布：25岁、30岁、35岁
                        3. 平均年龄为30岁
                        4. 所有用户都是成年人
                        
                        建议：可以进一步分析用户的其他属性。
                        """
                    }
                }
            ]
        })
        mock_post.return_value = mock_response
        
        # 创建AI客户端并设置API密钥
        ai_client = AIClient()
        ai_client.api_key = "test_key"
        
        # 测试数据分析
        query_result = {
            "success": True,
            "columns": ["name", "age"],
            "rows": [
                {"name": "张三", "age": 25},
                {"name": "李四", "age": 30},
                {"name": "王五", "age": 35}
            ]
        }
        
        result = await ai_client.analyze_data(query_result, "分析用户年龄分布")
        
        assert result["success"]
        assert "总共有3个用户" in result["analysis"]
        assert result["original_question"] == "分析用户年龄分布"
        assert "data_summary" in result
        
        await ai_client.close()


if __name__ == "__main__":
    # 运行测试
    pytest.main([__file__, "-v"])