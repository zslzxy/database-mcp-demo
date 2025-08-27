"""
Configuration management for database MCP
"""

import os
from typing import Optional
from pydantic_settings import BaseSettings
from pydantic import Field, ConfigDict


class DatabaseConfig(BaseSettings):
    """SQL Server数据库配置"""
    
    server: str = Field(default="localhost", env="DB_SERVER")
    port: int = Field(default=1433, env="DB_PORT")
    database: str = Field(default="master", env="DB_NAME")
    username: str = Field(default="sa", env="DB_USERNAME")
    password: str = Field(default="", env="DB_PASSWORD")
    driver: str = Field(default="ODBC Driver 17 for SQL Server", env="DB_DRIVER")
    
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
        )
    
    class Config:
        env_file = ".env"


class MCPConfig(BaseSettings):
    """MCP服务器配置"""
    
    host: str = Field(default="localhost", env="MCP_SERVER_HOST")
    port: int = Field(default=8000, env="MCP_SERVER_PORT")
    
    class Config:
        env_file = ".env"


class AIConfig(BaseSettings):
    """AI模型配置"""
    
    openai_api_key: Optional[str] = Field(default=None, env="OPENAI_API_KEY")
    openai_base_url: str = Field(default="https://api.openai.com/v1", env="OPENAI_BASE_URL")
    openai_model: str = Field(default="gpt-3.5-turbo", env="OPENAI_MODEL")
    
    class Config:
        env_file = ".env"


class LogConfig(BaseSettings):
    """日志配置"""
    
    level: str = Field(default="INFO", env="LOG_LEVEL")
    file: str = Field(default="logs/database_mcp.log", env="LOG_FILE")
    
    class Config:
        env_file = ".env"


class Settings:
    """全局配置管理"""
    
    def __init__(self):
        self.database = DatabaseConfig()
        self.mcp = MCPConfig()
        self.ai = AIConfig()
        self.log = LogConfig()


# 全局配置实例
settings = Settings()