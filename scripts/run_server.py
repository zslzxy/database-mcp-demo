#!/usr/bin/env python3
"""
MCP服务器启动脚本
"""

import sys
import os
import asyncio
from pathlib import Path

# 添加src目录到Python路径
project_root = Path(__file__).parent.parent
src_path = project_root / "src"
sys.path.insert(0, str(src_path))

from database_mcp.server.server import main


if __name__ == "__main__":
    print("启动Database MCP服务器...")
    print("按Ctrl+C停止服务器")
    print("-" * 40)
    
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n服务器已停止")
    except Exception as e:
        print(f"服务器启动失败: {e}")
        sys.exit(1)