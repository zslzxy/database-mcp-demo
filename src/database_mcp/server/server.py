"""
MCP Server implementation for SQL Server database queries
"""

import asyncio
import json
from typing import Any, Dict, List, Optional, Sequence
from mcp.server import Server
from mcp.server.models import InitializationOptions
from mcp.server.stdio import stdio_server
from mcp.types import (
    Resource,
    Tool,
    TextContent,
    ImageContent,
    EmbeddedResource,
    LoggingLevel
)
from loguru import logger

from ..common.database import db_manager
from ..common.logger import setup_logger


class DatabaseMCPServer:
    """数据库MCP服务器"""
    
    def __init__(self):
        self.server = Server("database-mcp-server")
        self.setup_handlers()
    
    def setup_handlers(self):
        """设置MCP服务器处理器"""
        
        @self.server.list_resources()
        async def handle_list_resources() -> List[Resource]:
            """列出可用的资源"""
            return [
                Resource(
                    uri="database://tables",
                    name="Database Tables",
                    description="List of all tables in the database",
                    mimeType="application/json"
                ),
                Resource(
                    uri="database://schema",
                    name="Database Schema",
                    description="Complete database schema information",
                    mimeType="application/json"
                )
            ]
        
        @self.server.read_resource()
        async def handle_read_resource(uri: str) -> str:
            """读取资源内容"""
            logger.info(f"Reading resource: {uri}")
            
            if uri == "database://tables":
                success, result = db_manager.get_all_tables()
                if success:
                    return json.dumps(result, indent=2, ensure_ascii=False)
                else:
                    return json.dumps({"error": result}, indent=2, ensure_ascii=False)
            
            elif uri == "database://schema":
                # 获取所有表的完整schema信息
                success, tables_result = db_manager.get_all_tables()
                if not success:
                    return json.dumps({"error": tables_result}, indent=2, ensure_ascii=False)
                
                schema_info = {"tables": {}}
                for table_row in tables_result.get('rows', []):
                    table_name = table_row['TABLE_NAME']
                    success, schema_result = db_manager.get_table_schema(table_name)
                    if success:
                        schema_info["tables"][table_name] = schema_result
                    else:
                        schema_info["tables"][table_name] = {"error": schema_result}
                
                return json.dumps(schema_info, indent=2, ensure_ascii=False)
            
            else:
                return json.dumps({"error": f"Unknown resource: {uri}"}, indent=2, ensure_ascii=False)
        
        @self.server.list_tools()
        async def handle_list_tools() -> List[Tool]:
            """列出可用的工具"""
            return [
                Tool(
                    name="execute_sql_query",
                    description="Execute a SQL query on the SQL Server database",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "query": {
                                "type": "string",
                                "description": "The SQL query to execute"
                            },
                            "validate_only": {
                                "type": "boolean",
                                "description": "If true, only validate the query without executing it",
                                "default": False
                            }
                        },
                        "required": ["query"]
                    }
                ),
                Tool(
                    name="get_table_info",
                    description="Get detailed information about a specific table",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "table_name": {
                                "type": "string",
                                "description": "Name of the table to get information about"
                            }
                        },
                        "required": ["table_name"]
                    }
                ),
                Tool(
                    name="list_tables",
                    description="List all tables in the database",
                    inputSchema={
                        "type": "object",
                        "properties": {},
                        "additionalProperties": False
                    }
                ),
                Tool(
                    name="validate_sql",
                    description="Validate SQL query syntax without executing it",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "query": {
                                "type": "string",
                                "description": "The SQL query to validate"
                            }
                        },
                        "required": ["query"]
                    }
                )
            ]
        
        @self.server.call_tool()
        async def handle_call_tool(name: str, arguments: Dict[str, Any]) -> List[TextContent]:
            """处理工具调用"""
            logger.info(f"Tool called: {name} with arguments: {arguments}")
            
            try:
                if name == "execute_sql_query":
                    query = arguments.get("query", "")
                    validate_only = arguments.get("validate_only", False)
                    
                    if validate_only:
                        # 只验证查询
                        is_valid, message = db_manager.validate_query(query)
                        result = {
                            "valid": is_valid,
                            "message": message,
                            "query": query
                        }
                    else:
                        # 执行查询
                        success, result = db_manager.execute_query(query)
                        if not success:
                            result = {
                                "success": False,
                                "error": result,
                                "query": query
                            }
                        else:
                            result["success"] = True
                            result["query"] = query
                    
                    return [TextContent(
                        type="text",
                        text=json.dumps(result, indent=2, ensure_ascii=False, default=str)
                    )]
                
                elif name == "get_table_info":
                    table_name = arguments.get("table_name", "")
                    success, result = db_manager.get_table_schema(table_name)
                    
                    if success:
                        response = {
                            "success": True,
                            "table_name": table_name,
                            "schema": result
                        }
                    else:
                        response = {
                            "success": False,
                            "table_name": table_name,
                            "error": result
                        }
                    
                    return [TextContent(
                        type="text",
                        text=json.dumps(response, indent=2, ensure_ascii=False, default=str)
                    )]
                
                elif name == "list_tables":
                    success, result = db_manager.get_all_tables()
                    
                    if success:
                        response = {
                            "success": True,
                            "tables": result
                        }
                    else:
                        response = {
                            "success": False,
                            "error": result
                        }
                    
                    return [TextContent(
                        type="text",
                        text=json.dumps(response, indent=2, ensure_ascii=False, default=str)
                    )]
                
                elif name == "validate_sql":
                    query = arguments.get("query", "")
                    is_valid, message = db_manager.validate_query(query)
                    
                    result = {
                        "valid": is_valid,
                        "message": message,
                        "query": query
                    }
                    
                    return [TextContent(
                        type="text",
                        text=json.dumps(result, indent=2, ensure_ascii=False)
                    )]
                
                else:
                    return [TextContent(
                        type="text",
                        text=json.dumps({"error": f"Unknown tool: {name}"}, indent=2, ensure_ascii=False)
                    )]
            
            except Exception as e:
                logger.error(f"Error in tool {name}: {e}")
                return [TextContent(
                    type="text",
                    text=json.dumps({"error": str(e)}, indent=2, ensure_ascii=False)
                )]
    
    async def run(self):
        """运行MCP服务器"""
        logger.info("Starting Database MCP Server...")
        
        # 测试数据库连接
        if not db_manager.connect():
            logger.error("Failed to connect to database. Server will still start but database operations will fail.")
        else:
            logger.info("Database connection established successfully")
        
        # 运行服务器
        async with stdio_server() as (read_stream, write_stream):
            await self.server.run(
                read_stream,
                write_stream,
                InitializationOptions(
                    server_name="database-mcp-server",
                    server_version="0.1.0",
                    capabilities=self.server.get_capabilities(
                        notification_options=None,
                        experimental_capabilities={}
                    )
                )
            )


async def main():
    """主函数"""
    server = DatabaseMCPServer()
    await server.run()


if __name__ == "__main__":
    asyncio.run(main())