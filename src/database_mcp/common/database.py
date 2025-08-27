"""
Database connection and query utilities
"""

try:
    import pyodbc
    PYODBC_AVAILABLE = True
except ImportError:
    PYODBC_AVAILABLE = False
    pyodbc = None

import pandas as pd
from typing import List, Dict, Any, Optional, Tuple
from loguru import logger
from .config import settings


class DatabaseManager:
    """SQL Server数据库管理器"""
    
    def __init__(self):
        self.connection_string = settings.database.connection_string
        self._connection: Optional[Any] = None
    
    def connect(self) -> bool:
        """连接到数据库"""
        if not PYODBC_AVAILABLE:
            logger.error("pyodbc is not available. Please install ODBC drivers and pyodbc.")
            return False
            
        try:
            self._connection = pyodbc.connect(self.connection_string)
            logger.info("Successfully connected to SQL Server database")
            return True
        except Exception as e:
            logger.error(f"Failed to connect to database: {e}")
            return False
    
    def disconnect(self):
        """断开数据库连接"""
        if self._connection:
            self._connection.close()
            self._connection = None
            logger.info("Disconnected from database")
    
    def is_connected(self) -> bool:
        """检查数据库连接状态"""
        try:
            if self._connection:
                self._connection.execute("SELECT 1")
                return True
        except:
            pass
        return False
    
    def execute_query(self, query: str, params: Optional[Tuple] = None) -> Tuple[bool, Any]:
        """
        执行SQL查询
        
        Args:
            query: SQL查询语句
            params: 查询参数
            
        Returns:
            Tuple[bool, Any]: (是否成功, 结果数据或错误信息)
        """
        if not self.is_connected():
            if not self.connect():
                return False, "Failed to connect to database"
        
        try:
            cursor = self._connection.cursor()
            
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)
            
            # 判断是否是查询语句
            if query.strip().upper().startswith(('SELECT', 'WITH', 'SHOW', 'DESCRIBE', 'EXPLAIN')):
                # 查询语句，返回结果
                columns = [column[0] for column in cursor.description]
                rows = cursor.fetchall()
                
                # 转换为字典列表
                result = []
                for row in rows:
                    result.append(dict(zip(columns, row)))
                
                logger.info(f"Query executed successfully, returned {len(result)} rows")
                return True, {
                    'columns': columns,
                    'rows': result,
                    'row_count': len(result)
                }
            else:
                # 非查询语句，提交事务
                self._connection.commit()
                affected_rows = cursor.rowcount
                logger.info(f"Query executed successfully, affected {affected_rows} rows")
                return True, {
                    'affected_rows': affected_rows,
                    'message': 'Query executed successfully'
                }
                
        except Exception as e:
            logger.error(f"Failed to execute query: {e}")
            return False, str(e)
    
    def get_table_schema(self, table_name: str) -> Tuple[bool, Any]:
        """
        获取表结构信息
        
        Args:
            table_name: 表名
            
        Returns:
            Tuple[bool, Any]: (是否成功, 表结构信息或错误信息)
        """
        query = """
        SELECT 
            COLUMN_NAME,
            DATA_TYPE,
            IS_NULLABLE,
            COLUMN_DEFAULT,
            CHARACTER_MAXIMUM_LENGTH,
            NUMERIC_PRECISION,
            NUMERIC_SCALE
        FROM INFORMATION_SCHEMA.COLUMNS 
        WHERE TABLE_NAME = ?
        ORDER BY ORDINAL_POSITION
        """
        
        return self.execute_query(query, (table_name,))
    
    def get_all_tables(self) -> Tuple[bool, Any]:
        """
        获取所有表名
        
        Returns:
            Tuple[bool, Any]: (是否成功, 表名列表或错误信息)
        """
        query = """
        SELECT TABLE_NAME, TABLE_TYPE
        FROM INFORMATION_SCHEMA.TABLES 
        WHERE TABLE_TYPE = 'BASE TABLE'
        ORDER BY TABLE_NAME
        """
        
        return self.execute_query(query)
    
    def validate_query(self, query: str) -> Tuple[bool, str]:
        """
        验证SQL查询语句的语法
        
        Args:
            query: SQL查询语句
            
        Returns:
            Tuple[bool, str]: (是否有效, 错误信息)
        """
        try:
            # 简单的语法检查
            query = query.strip()
            if not query:
                return False, "Query is empty"
            
            # 检查危险操作
            dangerous_keywords = ['DROP', 'DELETE', 'TRUNCATE', 'ALTER', 'CREATE', 'INSERT', 'UPDATE']
            query_upper = query.upper()
            
            for keyword in dangerous_keywords:
                if keyword in query_upper:
                    return False, f"Dangerous operation '{keyword}' is not allowed"
            
            # 尝试解析查询（使用SET PARSEONLY ON）
            if self.is_connected() or self.connect():
                cursor = self._connection.cursor()
                cursor.execute("SET PARSEONLY ON")
                cursor.execute(query)
                cursor.execute("SET PARSEONLY OFF")
                return True, "Query is valid"
            else:
                return False, "Cannot connect to database for validation"
                
        except Exception as e:
            return False, f"Query validation failed: {str(e)}"
    
    def __enter__(self):
        """上下文管理器入口"""
        self.connect()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """上下文管理器出口"""
        self.disconnect()


# 全局数据库管理器实例
db_manager = DatabaseManager()