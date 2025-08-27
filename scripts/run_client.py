#!/usr/bin/env python3
"""
MCP客户端启动脚本
"""

import sys
import os
import asyncio
from pathlib import Path

# 添加src目录到Python路径
project_root = Path(__file__).parent.parent
src_path = project_root / "src"
sys.path.insert(0, str(src_path))

from database_mcp.client.client import main


if __name__ == "__main__":
    print("启动Database MCP客户端...")
    print("-" * 40)
    
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n客户端已退出")
    except Exception as e:
        print(f"客户端启动失败: {e}")
        sys.exit(1)