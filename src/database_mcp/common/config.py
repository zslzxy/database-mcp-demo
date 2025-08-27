"""
Configuration management for Database MCP Demo
"""

import os
from typing import Optional
from pydantic_settings import BaseSettings
from pydantic import Field, ConfigDict


class DatabaseConfig(BaseSettings):
    """SQL Server数据库配置"""
    
    server: str = Field(default="localhost", description="数据库服务器地址")
    port: int = Field(default=1433, description="数据库端口")
    database: str = Field(default="master", description="数据库名称")
    username: str = Field(default="sa", description="用户名")
    password: str = Field(default="", description="密码")
    driver: str = Field(default="ODBC Driver 17 for SQL Server", description="ODBC驱动")
    
    model_config = ConfigDict(
        env_file=".env",
        env_prefix="DB_",
        case_sensitive=False
    )
    
    @property
    def connection_string(self) -> str:
        """生成数据库连接字符串"""
        return (
            f"DRIVER={{{self.driver}}};"
            f"SERVER={self.server},{self.port};"
            f"DATABASE={self.database};"
            f"UID={self.username};"
            f"PWD={self.password};"
            "TrustServerCertificate=yes;"
            "Encrypt=yes;"
        )


class MCPConfig(BaseSettings):
    """MCP服务器配置"""
    
    host: str = Field(default="localhost", description="MCP服务器主机")
    port: int = Field(default=8000, description="MCP服务器端口")
    
    model_config = ConfigDict(
        env_file=".env",
        env_prefix="MCP_SERVER_",
        case_sensitive=False
    )


class AIConfig(BaseSettings):
    """AI服务配置"""
    
    api_key: Optional[str] = Field(default=None, description="OpenAI API密钥")
    base_url: str = Field(default="https://api.openai.com/v1", description="API基础URL")
    model: str = Field(default="gpt-3.5-turbo", description="使用的模型")
    max_tokens: int = Field(default=1000, description="最大token数")
    temperature: float = Field(default=0.1, description="温度参数")
    
    model_config = ConfigDict(
        env_file=".env",
        env_prefix="OPENAI_",
        case_sensitive=False
    )


class LogConfig(BaseSettings):
    """日志配置"""
    
    level: str = Field(default="INFO", description="日志级别")
    file: str = Field(default="logs/database_mcp.log", description="日志文件路径")
    
    model_config = ConfigDict(
        env_file=".env",
        env_prefix="LOG_",
        case_sensitive=False
    )


class Settings(BaseSettings):
    """全局设置"""
    
    database: DatabaseConfig = DatabaseConfig()
    mcp: MCPConfig = MCPConfig()
    ai: AIConfig = AIConfig()
    log: LogConfig = LogConfig()
    
    model_config = ConfigDict(env_file=".env")


# 全局设置实例
settings = Settings()