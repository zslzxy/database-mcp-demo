"""
MCP客户端模块入口点
"""

import asyncio
from .client import main

if __name__ == "__main__":
    asyncio.run(main())