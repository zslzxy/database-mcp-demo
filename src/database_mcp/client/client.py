"""
Main client application for database MCP demo
"""

import asyncio
import json
import sys
from typing import Optional
from loguru import logger

from .mcp_client import DatabaseMCPClient, query_database
from ..common.logger import setup_logger


class DatabaseMCPApp:
    """数据库MCP应用主类"""
    
    def __init__(self):
        self.client = None
    
    async def start_interactive_mode(self):
        """启动交互模式"""
        print("=== 数据库MCP客户端 ===")
        print("输入自然语言问题来查询数据库，输入 'quit' 或 'exit' 退出")
        print("输入 'help' 查看帮助信息")
        print("-" * 50)
        
        async with DatabaseMCPClient() as client:
            self.client = client
            
            while True:
                try:
                    # 获取用户输入
                    question = input("\n请输入您的问题: ").strip()
                    
                    if not question:
                        continue
                    
                    # 处理特殊命令
                    if question.lower() in ['quit', 'exit', '退出']:
                        print("再见！")
                        break
                    
                    elif question.lower() in ['help', '帮助']:
                        self.show_help()
                        continue
                    
                    elif question.lower() in ['schema', '表结构']:
                        await self.show_schema()
                        continue
                    
                    elif question.lower() in ['tables', '表列表']:
                        await self.show_tables()
                        continue
                    
                    # 处理自然语言查询
                    print("\n正在处理您的问题...")
                    result = await client.process_natural_language_query(question)
                    
                    # 显示结果
                    self.display_result(result)
                
                except KeyboardInterrupt:
                    print("\n\n程序被用户中断")
                    break
                except Exception as e:
                    logger.error(f"Error in interactive mode: {e}")
                    print(f"发生错误: {e}")
    
    def show_help(self):
        """显示帮助信息"""
        help_text = """
=== 帮助信息 ===

支持的命令：
- help/帮助: 显示此帮助信息
- schema/表结构: 显示数据库表结构
- tables/表列表: 显示所有表名
- quit/exit/退出: 退出程序

自然语言查询示例：
- "显示所有用户信息"
- "查询销售额最高的前10个产品"
- "统计每个月的订单数量"
- "找出年龄大于30岁的用户"

注意：
- 系统会自动将您的问题转换为SQL查询
- 只支持查询操作，不支持修改数据
- 如果问题不够明确，系统会尝试生成最合理的查询
"""
        print(help_text)
    
    async def show_schema(self):
        """显示数据库表结构"""
        if not self.client:
            print("客户端未初始化")
            return
        
        print("\n正在获取数据库表结构...")
        schema_info = await self.client.get_schema_info()
        
        if "error" in schema_info:
            print(f"获取表结构失败: {schema_info['error']}")
            return
        
        print("\n=== 数据库表结构 ===")
        for table_name, table_info in schema_info.get("tables", {}).items():
            print(f"\n表名: {table_name}")
            if "rows" in table_info:
                print("字段信息:")
                for column in table_info["rows"]:
                    column_name = column.get("COLUMN_NAME", "")
                    data_type = column.get("DATA_TYPE", "")
                    is_nullable = column.get("IS_NULLABLE", "")
                    print(f"  - {column_name} ({data_type}) {'NULL' if is_nullable == 'YES' else 'NOT NULL'}")
            else:
                print("  无法获取字段信息")
    
    async def show_tables(self):
        """显示所有表名"""
        if not self.client:
            print("客户端未初始化")
            return
        
        print("\n正在获取表列表...")
        result = await self.client.call_tool("list_tables", {})
        
        if "result" in result and result["result"]:
            try:
                content = result["result"][0].get("text", "{}")
                tables_data = json.loads(content)
                
                if tables_data.get("success", False):
                    print("\n=== 数据库表列表 ===")
                    for table_row in tables_data.get("tables", {}).get("rows", []):
                        table_name = table_row.get("TABLE_NAME", "")
                        table_type = table_row.get("TABLE_TYPE", "")
                        print(f"- {table_name} ({table_type})")
                else:
                    print(f"获取表列表失败: {tables_data.get('error', '未知错误')}")
            except Exception as e:
                print(f"解析表列表失败: {e}")
        else:
            print("获取表列表失败: 无效响应")
    
    def display_result(self, result: dict):
        """显示查询结果"""
        print("\n" + "="*60)
        
        if not result.get("success", False):
            print("❌ 查询失败")
            print(f"错误信息: {result.get('error', '未知错误')}")
            
            if "generated_sql" in result:
                print(f"\n生成的SQL: {result['generated_sql']}")
            
            return
        
        print("✅ 查询成功")
        print(f"\n问题: {result.get('question', '')}")
        
        # 显示生成的SQL
        if "generated_sql" in result:
            print(f"\n生成的SQL查询:")
            print(f"```sql\n{result['generated_sql']}\n```")
        
        # 显示SQL解释
        if "sql_explanation" in result:
            print(f"\nSQL解释:")
            print(result['sql_explanation'])
        
        # 显示数据摘要
        data_summary = result.get("data_summary", {})
        if data_summary:
            print(f"\n数据摘要:")
            print(f"- 总行数: {data_summary.get('total_rows', 0)}")
            print(f"- 总列数: {data_summary.get('total_columns', 0)}")
            
            if data_summary.get('columns'):
                print(f"- 列名: {', '.join(data_summary['columns'])}")
        
        # 显示AI分析结果
        if "analysis" in result:
            print(f"\n分析结果:")
            print(result['analysis'])
        
        # 显示原始数据（如果数据量不大）
        query_result = result.get("query_result", {})
        if query_result.get("rows"):
            rows = query_result["rows"]
            if len(rows) <= 10:  # 只显示前10行
                print(f"\n查询数据:")
                print(json.dumps(rows, indent=2, ensure_ascii=False, default=str))
            else:
                print(f"\n查询返回了 {len(rows)} 行数据，仅显示前5行:")
                print(json.dumps(rows[:5], indent=2, ensure_ascii=False, default=str))
        
        print("="*60)
    
    async def run_single_query(self, question: str):
        """运行单个查询"""
        print(f"处理问题: {question}")
        result = await query_database(question)
        self.display_result(result)


async def main():
    """主函数"""
    app = DatabaseMCPApp()
    
    # 检查命令行参数
    if len(sys.argv) > 1:
        # 单次查询模式
        question = " ".join(sys.argv[1:])
        await app.run_single_query(question)
    else:
        # 交互模式
        await app.start_interactive_mode()


if __name__ == "__main__":
    asyncio.run(main())