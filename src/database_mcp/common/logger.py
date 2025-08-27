"""
Logging configuration for database MCP
"""

import os
import sys
from pathlib import Path
from loguru import logger
from .config import settings


def setup_logger():
    """设置日志配置"""
    
    # 移除默认的logger
    logger.remove()
    
    # 确保日志目录存在
    log_file_path = Path(settings.log.file)
    log_file_path.parent.mkdir(parents=True, exist_ok=True)
    
    # 控制台输出
    logger.add(
        sys.stdout,
        level=settings.log.level,
        format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | "
               "<level>{level: <8}</level> | "
               "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - "
               "<level>{message}</level>",
        colorize=True
    )
    
    # 文件输出
    logger.add(
        settings.log.file,
        level=settings.log.level,
        format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
        rotation="10 MB",
        retention="7 days",
        compression="zip"
    )
    
    return logger


# 初始化日志
setup_logger()