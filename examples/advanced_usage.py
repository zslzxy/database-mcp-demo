"""
高级使用示例
"""

import asyncio
import os
import sys
import json

# 添加src目录到Python路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from database_mcp.client.mcp_client import DatabaseMCPClient
from database_mcp.client.ai_client import ai_client


async def schema_analysis_example():
    """数据库schema分析示例"""
    print("=== 数据库Schema分析示例 ===\n")
    
    async with DatabaseMCPClient() as client:
        # 获取完整的schema信息
        print("正在获取数据库schema信息...")
        schema_info = await client.get_schema_info()
        
        if "error" in schema_info:
            print(f"获取schema失败: {schema_info['error']}")
            return
        
        print("✅ Schema信息获取成功")
        print(f"数据库包含 {len(schema_info.get('tables', {}))} 个表")
        
        # 分析每个表
        for table_name, table_info in schema_info.get("tables", {}).items():
            print(f"\n表名: {table_name}")
            
            if "rows" in table_info:
                columns = table_info["rows"]
                print(f"  字段数量: {len(columns)}")
                
                # 分析字段类型
                type_counts = {}
                nullable_count = 0
                
                for column in columns:
                    data_type = column.get("DATA_TYPE", "unknown")
                    type_counts[data_type] = type_counts.get(data_type, 0) + 1
                    
                    if column.get("IS_NULLABLE") == "YES":
                        nullable_count += 1
                
                print(f"  可空字段: {nullable_count}/{len(columns)}")
                print(f"  字段类型分布: {type_counts}")
            else:
                print("  无法获取字段信息")


async def complex_query_example():
    """复杂查询示例"""
    print("=== 复杂查询示例 ===\n")
    
    # 复杂的自然语言问题
    complex_questions = [
        "分析销售数据，找出每个月销售额的趋势",
        "统计不同产品类别的平均价格和销量",
        "找出购买频率最高的客户群体",
        "分析用户注册时间分布，按季度统计",
        "计算每个销售员的业绩排名和提成"
    ]
    
    async with DatabaseMCPClient() as client:
        for i, question in enumerate(complex_questions, 1):
            print(f"{i}. 复杂问题: {question}")
            print("-" * 60)
            
            try:
                result = await client.process_natural_language_query(question)
                
                if result.get("success", False):
                    print("✅ 处理成功")
                    
                    # 显示生成的SQL
                    sql = result.get("generated_sql", "")
                    if sql:
                        print(f"生成的SQL查询:")
                        print(f"```sql\n{sql}\n```")
                    
                    # 显示分析结果
                    analysis = result.get("analysis", "")
                    if analysis:
                        print(f"AI分析结果:")
                        print(analysis)
                    
                    # 显示数据统计
                    data_summary = result.get("data_summary", {})
                    if data_summary:
                        print(f"数据统计: {data_summary.get('total_rows', 0)} 行, {data_summary.get('total_columns', 0)} 列")
                
                else:
                    print("❌ 处理失败")
                    print(f"错误: {result.get('error', '未知错误')}")
                    
                    # 显示生成的SQL（如果有）
                    if "generated_sql" in result:
                        print(f"尝试生成的SQL: {result['generated_sql']}")
            
            except Exception as e:
                print(f"❌ 发生异常: {e}")
            
            print("\n" + "="*80 + "\n")


async def ai_integration_example():
    """AI集成示例"""
    print("=== AI集成示例 ===\n")
    
    # 测试AI客户端的各种功能
    test_schema = {
        "tables": {
            "users": {
                "rows": [
                    {"COLUMN_NAME": "id", "DATA_TYPE": "int", "IS_NULLABLE": "NO"},
                    {"COLUMN_NAME": "name", "DATA_TYPE": "varchar", "IS_NULLABLE": "NO"},
                    {"COLUMN_NAME": "email", "DATA_TYPE": "varchar", "IS_NULLABLE": "YES"},
                    {"COLUMN_NAME": "age", "DATA_TYPE": "int", "IS_NULLABLE": "YES"},
                    {"COLUMN_NAME": "created_at", "DATA_TYPE": "datetime", "IS_NULLABLE": "NO"}
                ]
            },
            "orders": {
                "rows": [
                    {"COLUMN_NAME": "id", "DATA_TYPE": "int", "IS_NULLABLE": "NO"},
                    {"COLUMN_NAME": "user_id", "DATA_TYPE": "int", "IS_NULLABLE": "NO"},
                    {"COLUMN_NAME": "amount", "DATA_TYPE": "decimal", "IS_NULLABLE": "NO"},
                    {"COLUMN_NAME": "order_date", "DATA_TYPE": "datetime", "IS_NULLABLE": "NO"}
                ]
            }
        }
    }
    
    # 测试SQL生成
    questions = [
        "查询所有用户的基本信息",
        "统计每个用户的订单总金额",
        "找出最近30天的订单",
        "按年龄段分组统计用户数量"
    ]
    
    for question in questions:
        print(f"问题: {question}")
        print("-" * 40)
        
        try:
            # 生成SQL
            sql_result = await ai_client.generate_sql(question, test_schema)
            
            if sql_result.get("success", False):
                print("✅ SQL生成成功")
                print(f"生成的SQL: {sql_result.get('sql', '')}")
                print(f"解释: {sql_result.get('explanation', '')}")
            else:
                print("❌ SQL生成失败")
                print(f"错误: {sql_result.get('error', '未知错误')}")
        
        except Exception as e:
            print(f"❌ 发生异常: {e}")
        
        print("\n" + "-"*60 + "\n")
    
    # 测试数据分析
    print("=== 数据分析测试 ===")
    
    sample_query_result = {
        "success": True,
        "columns": ["name", "age", "order_count", "total_amount"],
        "rows": [
            {"name": "张三", "age": 25, "order_count": 5, "total_amount": 1500.00},
            {"name": "李四", "age": 30, "order_count": 3, "total_amount": 800.00},
            {"name": "王五", "age": 35, "order_count": 8, "total_amount": 2200.00}
        ],
        "row_count": 3
    }
    
    try:
        analysis_result = await ai_client.analyze_data(
            sample_query_result, 
            "统计每个用户的订单数量和总金额"
        )
        
        if analysis_result.get("success", False):
            print("✅ 数据分析成功")
            print(f"分析结果: {analysis_result.get('analysis', '')}")
        else:
            print("❌ 数据分析失败")
            print(f"错误: {analysis_result.get('error', '未知错误')}")
    
    except Exception as e:
        print(f"❌ 数据分析异常: {e}")


async def error_handling_example():
    """错误处理示例"""
    print("=== 错误处理示例 ===\n")
    
    async with DatabaseMCPClient() as client:
        # 测试各种错误情况
        error_cases = [
            ("无效的SQL语法", "SELECT * FORM invalid_table"),
            ("不存在的表", "SELECT * FROM non_existent_table"),
            ("危险操作", "DROP TABLE users"),
            ("空查询", ""),
            ("复杂的无效查询", "SELECT * FROM users WHERE invalid_column = 'test'")
        ]
        
        for case_name, sql in error_cases:
            print(f"测试案例: {case_name}")
            print(f"SQL: {sql}")
            print("-" * 40)
            
            try:
                # 先验证SQL
                validation_result = await client.execute_sql(sql, validate_only=True)
                print(f"验证结果: {validation_result}")
                
                # 如果验证通过，尝试执行
                if validation_result.get("valid", False):
                    execution_result = await client.execute_sql(sql)
                    print(f"执行结果: {execution_result}")
                else:
                    print("SQL验证失败，跳过执行")
            
            except Exception as e:
                print(f"发生异常: {e}")
            
            print("\n" + "-"*60 + "\n")


if __name__ == "__main__":
    print("高级使用示例 - 请确保已配置数据库连接")
    print("="*60 + "\n")
    
    # 运行各种示例
    asyncio.run(schema_analysis_example())
    print("\n" + "="*80 + "\n")
    
    asyncio.run(complex_query_example())
    print("\n" + "="*80 + "\n")
    
    asyncio.run(ai_integration_example())
    print("\n" + "="*80 + "\n")
    
    asyncio.run(error_handling_example())