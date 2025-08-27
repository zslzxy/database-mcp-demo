#!/usr/bin/env python3
"""
设置脚本 - 自动化项目初始化
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path


def run_command(command, check=True):
    """运行命令并处理错误"""
    print(f"执行命令: {command}")
    try:
        result = subprocess.run(command, shell=True, check=check, capture_output=True, text=True)
        if result.stdout:
            print(result.stdout)
        return result.returncode == 0
    except subprocess.CalledProcessError as e:
        print(f"命令执行失败: {e}")
        if e.stderr:
            print(f"错误信息: {e.stderr}")
        return False


def check_python_version():
    """检查Python版本"""
    print("检查Python版本...")
    if sys.version_info < (3, 8):
        print("错误: 需要Python 3.8或更高版本")
        return False
    print(f"Python版本: {sys.version}")
    return True


def check_dependencies():
    """检查系统依赖"""
    print("检查系统依赖...")
    
    # 检查pip
    if not shutil.which("pip"):
        print("错误: 未找到pip")
        return False
    
    # 检查git
    if not shutil.which("git"):
        print("警告: 未找到git，某些功能可能不可用")
    
    return True


def create_virtual_environment():
    """创建虚拟环境"""
    print("创建虚拟环境...")
    
    venv_path = Path("venv")
    if venv_path.exists():
        print("虚拟环境已存在，跳过创建")
        return True
    
    return run_command(f"{sys.executable} -m venv venv")


def install_dependencies():
    """安装依赖"""
    print("安装项目依赖...")
    
    # 确定pip路径
    if os.name == 'nt':  # Windows
        pip_path = "venv\\Scripts\\pip"
    else:  # Unix-like
        pip_path = "venv/bin/pip"
    
    # 升级pip
    if not run_command(f"{pip_path} install --upgrade pip"):
        return False
    
    # 安装开发依赖
    if not run_command(f"{pip_path} install -e \".[dev]\""):
        return False
    
    return True


def setup_environment_file():
    """设置环境配置文件"""
    print("设置环境配置文件...")
    
    env_file = Path(".env")
    env_example = Path(".env.example")
    
    if env_file.exists():
        print(".env文件已存在，跳过创建")
        return True
    
    if env_example.exists():
        shutil.copy(env_example, env_file)
        print("已从.env.example创建.env文件")
        print("请编辑.env文件配置数据库连接信息")
    else:
        print("警告: .env.example文件不存在")
    
    return True


def create_directories():
    """创建必要的目录"""
    print("创建必要的目录...")
    
    directories = ["logs", "config", "data"]
    
    for directory in directories:
        dir_path = Path(directory)
        if not dir_path.exists():
            dir_path.mkdir(parents=True, exist_ok=True)
            print(f"创建目录: {directory}")
    
    return True


def run_tests():
    """运行测试"""
    print("运行测试...")
    
    # 确定python路径
    if os.name == 'nt':  # Windows
        python_path = "venv\\Scripts\\python"
    else:  # Unix-like
        python_path = "venv/bin/python"
    
    return run_command(f"{python_path} -m pytest tests/ -v", check=False)


def main():
    """主函数"""
    print("=== Database MCP Demo 项目设置 ===\n")
    
    # 检查基本要求
    if not check_python_version():
        sys.exit(1)
    
    if not check_dependencies():
        sys.exit(1)
    
    # 设置项目
    steps = [
        ("创建虚拟环境", create_virtual_environment),
        ("安装依赖", install_dependencies),
        ("设置环境文件", setup_environment_file),
        ("创建目录", create_directories),
        ("运行测试", run_tests),
    ]
    
    failed_steps = []
    
    for step_name, step_func in steps:
        print(f"\n--- {step_name} ---")
        if not step_func():
            failed_steps.append(step_name)
            print(f"❌ {step_name} 失败")
        else:
            print(f"✅ {step_name} 完成")
    
    # 总结
    print("\n" + "="*50)
    if failed_steps:
        print("❌ 设置过程中遇到问题:")
        for step in failed_steps:
            print(f"  - {step}")
        print("\n请检查错误信息并手动解决问题")
    else:
        print("✅ 项目设置完成!")
        print("\n下一步:")
        print("1. 编辑 .env 文件配置数据库连接")
        print("2. 运行服务器: python -m database_mcp.server.server")
        print("3. 运行客户端: python -m database_mcp.client.client")
    
    print("\n有关更多信息，请查看 README.md")


if __name__ == "__main__":
    main()