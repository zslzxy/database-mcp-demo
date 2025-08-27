"""
MCP Client for interacting with the database MCP server
"""

import asyncio
import json
import subprocess
import sys
from typing import Dict, Any, List, Optional
from loguru import logger

from .ai_client import ai_client


class DatabaseMCPClient:
    """数据库MCP客户端"""
    
    def __init__(self, server_command: Optional[List[str]] = None):
        """
        初始化MCP客户端
        
        Args:
            server_command: MCP服务器启动命令，如果为None则使用默认命令
        """
        self.server_command = server_command or [
            sys.executable, "-m", "database_mcp.server.server"
        ]
        self.server_process = None
        self.schema_cache = None
    
    async def start_server(self):
        """启动MCP服务器"""
        try:
            logger.info(f"Starting MCP server with command: {' '.join(self.server_command)}")
            self.server_process = await asyncio.create_subprocess_exec(
                *self.server_command,
                stdin=asyncio.subprocess.PIPE,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            logger.info("MCP server started successfully")
            return True
        except Exception as e:
            logger.error(f"Failed to start MCP server: {e}")
            return False
    
    async def stop_server(self):
        """停止MCP服务器"""
        if self.server_process:
            self.server_process.terminate()
            await self.server_process.wait()
            logger.info("MCP server stopped")
    
    async def send_mcp_request(self, method: str, params: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        发送MCP请求
        
        Args:
            method: MCP方法名
            params: 请求参数
            
        Returns:
            MCP响应
        """
        if not self.server_process:
            return {"error": "MCP server not started"}
        
        request = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": method,
            "params": params or {}
        }
        
        try:
            # 发送请求
            request_json = json.dumps(request) + "\n"
            self.server_process.stdin.write(request_json.encode())
            await self.server_process.stdin.drain()
            
            # 读取响应
            response_line = await self.server_process.stdout.readline()
            response = json.loads(response_line.decode().strip())
            
            return response
        except Exception as e:
            logger.error(f"Error sending MCP request: {e}")
            return {"error": str(e)}
    
    async def list_tools(self) -> Dict[str, Any]:
        """列出可用的工具"""
        return await self.send_mcp_request("tools/list")
    
    async def call_tool(self, tool_name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """
        调用工具
        
        Args:
            tool_name: 工具名称
            arguments: 工具参数
            
        Returns:
            工具执行结果
        """
        return await self.send_mcp_request("tools/call", {
            "name": tool_name,
            "arguments": arguments
        })
    
    async def get_schema_info(self, force_refresh: bool = False) -> Dict[str, Any]:
        """
        获取数据库schema信息
        
        Args:
            force_refresh: 是否强制刷新缓存
            
        Returns:
            Schema信息
        """
        if self.schema_cache and not force_refresh:
            return self.schema_cache
        
        # 获取所有表信息
        tables_result = await self.call_tool("list_tables", {})
        
        if "error" in tables_result:
            return {"error": tables_result["error"]}
        
        # 解析工具调用结果
        try:
            if "result" in tables_result and tables_result["result"]:
                content = tables_result["result"][0].get("text", "{}")
                tables_data = json.loads(content)
                
                if tables_data.get("success", False):
                    # 获取每个表的详细schema
                    schema_info = {"tables": {}}
                    
                    for table_row in tables_data.get("tables", {}).get("rows", []):
                        table_name = table_row.get("TABLE_NAME")
                        if table_name:
                            table_info_result = await self.call_tool("get_table_info", {
                                "table_name": table_name
                            })
                            
                            if "result" in table_info_result and table_info_result["result"]:
                                table_content = table_info_result["result"][0].get("text", "{}")
                                table_data = json.loads(table_content)
                                
                                if table_data.get("success", False):
                                    schema_info["tables"][table_name] = table_data.get("schema", {})
                    
                    self.schema_cache = schema_info
                    return schema_info
                else:
                    return {"error": tables_data.get("error", "Failed to get tables")}
            else:
                return {"error": "Invalid response from MCP server"}
        
        except Exception as e:
            logger.error(f"Error parsing schema info: {e}")
            return {"error": str(e)}
    
    async def execute_sql(self, query: str, validate_only: bool = False) -> Dict[str, Any]:
        """
        执行SQL查询
        
        Args:
            query: SQL查询语句
            validate_only: 是否只验证不执行
            
        Returns:
            查询结果
        """
        result = await self.call_tool("execute_sql_query", {
            "query": query,
            "validate_only": validate_only
        })
        
        if "result" in result and result["result"]:
            try:
                content = result["result"][0].get("text", "{}")
                return json.loads(content)
            except Exception as e:
                logger.error(f"Error parsing SQL result: {e}")
                return {"error": str(e)}
        else:
            return {"error": "Invalid response from MCP server"}
    
    async def process_natural_language_query(self, question: str) -> Dict[str, Any]:
        """
        处理自然语言查询
        
        Args:
            question: 用户的自然语言问题
            
        Returns:
            完整的查询处理结果
        """
        logger.info(f"Processing natural language query: {question}")
        
        try:
            # 1. 获取数据库schema信息
            schema_info = await self.get_schema_info()
            if "error" in schema_info:
                return {
                    "success": False,
                    "error": f"Failed to get database schema: {schema_info['error']}",
                    "question": question
                }
            
            # 2. 使用AI生成SQL查询
            sql_result = await ai_client.generate_sql(question, schema_info)
            if not sql_result.get("success", False):
                return {
                    "success": False,
                    "error": f"Failed to generate SQL: {sql_result.get('error', 'Unknown error')}",
                    "question": question
                }
            
            generated_sql = sql_result.get("sql", "")
            logger.info(f"Generated SQL: {generated_sql}")
            
            # 3. 验证SQL查询
            validation_result = await self.execute_sql(generated_sql, validate_only=True)
            if not validation_result.get("valid", False):
                return {
                    "success": False,
                    "error": f"Generated SQL is invalid: {validation_result.get('message', 'Unknown validation error')}",
                    "question": question,
                    "generated_sql": generated_sql,
                    "sql_explanation": sql_result.get("explanation", "")
                }
            
            # 4. 执行SQL查询
            query_result = await self.execute_sql(generated_sql)
            if not query_result.get("success", False):
                return {
                    "success": False,
                    "error": f"Failed to execute SQL: {query_result.get('error', 'Unknown execution error')}",
                    "question": question,
                    "generated_sql": generated_sql,
                    "sql_explanation": sql_result.get("explanation", "")
                }
            
            # 5. 使用AI分析查询结果
            analysis_result = await ai_client.analyze_data(query_result, question)
            
            # 6. 组合最终结果
            final_result = {
                "success": True,
                "question": question,
                "generated_sql": generated_sql,
                "sql_explanation": sql_result.get("explanation", ""),
                "query_result": query_result,
                "analysis": analysis_result.get("analysis", "无法分析查询结果") if analysis_result.get("success", False) else "分析失败",
                "data_summary": analysis_result.get("data_summary", {}) if analysis_result.get("success", False) else {}
            }
            
            logger.info("Natural language query processed successfully")
            return final_result
        
        except Exception as e:
            logger.error(f"Error processing natural language query: {e}")
            return {
                "success": False,
                "error": str(e),
                "question": question
            }
    
    async def __aenter__(self):
        """异步上下文管理器入口"""
        await self.start_server()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """异步上下文管理器出口"""
        await self.stop_server()
        await ai_client.close()


# 便捷函数
async def query_database(question: str, server_command: Optional[List[str]] = None) -> Dict[str, Any]:
    """
    便捷函数：处理自然语言数据库查询
    
    Args:
        question: 用户问题
        server_command: MCP服务器命令
        
    Returns:
        查询结果
    """
    async with DatabaseMCPClient(server_command) as client:
        return await client.process_natural_language_query(question)