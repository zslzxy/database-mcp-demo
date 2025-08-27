"""
基本使用示例
"""

import asyncio
import os
import sys

# 添加src目录到Python路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from database_mcp.client.mcp_client import query_database


async def basic_example():
    """基本使用示例"""
    print("=== 数据库MCP基本使用示例 ===\n")
    
    # 示例问题列表
    questions = [
        "显示所有表名",
        "查询用户表的结构",
        "统计用户总数",
        "查询最近注册的10个用户",
        "按年龄分组统计用户数量"
    ]
    
    for i, question in enumerate(questions, 1):
        print(f"{i}. 问题: {question}")
        print("-" * 50)
        
        try:
            # 处理自然语言查询
            result = await query_database(question)
            
            if result.get("success", False):
                print("✅ 查询成功")
                print(f"生成的SQL: {result.get('generated_sql', '')}")
                
                # 显示数据摘要
                data_summary = result.get("data_summary", {})
                if data_summary:
                    print(f"返回行数: {data_summary.get('total_rows', 0)}")
                
                # 显示AI分析
                analysis = result.get("analysis", "")
                if analysis:
                    print(f"分析结果: {analysis}")
            else:
                print("❌ 查询失败")
                print(f"错误: {result.get('error', '未知错误')}")
        
        except Exception as e:
            print(f"❌ 发生异常: {e}")
        
        print("\n" + "="*60 + "\n")


async def direct_sql_example():
    """直接SQL查询示例"""
    print("=== 直接SQL查询示例 ===\n")
    
    from database_mcp.client.mcp_client import DatabaseMCPClient
    
    async with DatabaseMCPClient() as client:
        # 获取表列表
        print("1. 获取所有表名:")
        result = await client.call_tool("list_tables", {})
        print(f"结果: {result}")
        
        print("\n" + "-"*50 + "\n")
        
        # 执行简单查询
        print("2. 执行简单查询:")
        sql_result = await client.execute_sql("SELECT 1 as test_column")
        print(f"结果: {sql_result}")
        
        print("\n" + "-"*50 + "\n")
        
        # 验证SQL语法
        print("3. 验证SQL语法:")
        validation_result = await client.execute_sql(
            "SELECT COUNT(*) FROM INFORMATION_SCHEMA.TABLES", 
            validate_only=True
        )
        print(f"验证结果: {validation_result}")


if __name__ == "__main__":
    print("请确保已经配置好数据库连接信息在.env文件中")
    print("示例将尝试连接到SQL Server数据库\n")
    
    # 运行基本示例
    asyncio.run(basic_example())
    
    print("\n" + "="*80 + "\n")
    
    # 运行直接SQL示例
    asyncio.run(direct_sql_example())