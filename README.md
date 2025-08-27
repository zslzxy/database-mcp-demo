# Database MCP Demo

一个基于MCP（Model Context Protocol）的SQL Server数据库查询系统，支持自然语言到SQL的转换和智能数据分析。

## 🚀 功能特性

- **MCP服务器端**：提供SQL Server数据库连接和查询功能
- **MCP客户端**：支持自然语言查询和AI分析
- **智能SQL生成**：基于OpenAI API将自然语言转换为SQL查询
- **数据分析**：自动分析查询结果并提供洞察
- **安全验证**：SQL查询安全性检查，防止危险操作
- **交互式界面**：命令行交互模式，支持实时查询

## 📋 系统要求

- Python 3.8+
- SQL Server数据库
- OpenAI API密钥（可选，用于AI功能）

## 🛠️ 安装步骤

### 1. 克隆项目

```bash
git clone <repository-url>
cd database-mcp-demo
```

### 2. 安装依赖

```bash
# 使用pip安装
pip install -r requirements.txt

# 或使用pip安装开发版本
pip install -e .

# 或使用pip安装开发依赖
pip install -e ".[dev]"
```

### 3. 配置环境

复制环境配置文件并编辑：

```bash
cp .env.example .env
```

编辑 `.env` 文件，配置数据库连接信息：

```env
# SQL Server数据库配置
DB_SERVER=your_server_address
DB_PORT=1433
DB_NAME=your_database_name
DB_USERNAME=your_username
DB_PASSWORD=your_password
DB_DRIVER=ODBC Driver 17 for SQL Server

# OpenAI API配置（可选）
OPENAI_API_KEY=your_openai_api_key
OPENAI_MODEL=gpt-3.5-turbo

# 日志配置
LOG_LEVEL=INFO
```

### 4. 安装SQL Server ODBC驱动

#### Windows
从Microsoft官网下载并安装 "Microsoft ODBC Driver for SQL Server"

#### Linux (Ubuntu/Debian)
```bash
curl https://packages.microsoft.com/keys/microsoft.asc | apt-key add -
curl https://packages.microsoft.com/config/ubuntu/20.04/prod.list > /etc/apt/sources.list.d/mssql-release.list
apt-get update
ACCEPT_EULA=Y apt-get install -y msodbcsql17
```

#### macOS
```bash
brew tap microsoft/mssql-release https://github.com/Microsoft/homebrew-mssql-release
brew update
HOMEBREW_NO_ENV_FILTERING=1 ACCEPT_EULA=Y brew install msodbcsql17 mssql-tools
```

## 🎯 使用方法

### 启动MCP服务器

```bash
# 方法1：直接运行
python -m database_mcp.server.server

# 方法2：使用安装的命令
database-mcp-server
```

### 启动MCP客户端

```bash
# 交互模式
python -m database_mcp.client.client

# 或使用安装的命令
database-mcp-client

# 单次查询模式
python -m database_mcp.client.client "查询所有用户信息"
```

### 交互式使用示例

```
=== 数据库MCP客户端 ===
输入自然语言问题来查询数据库，输入 'quit' 或 'exit' 退出

请输入您的问题: 显示所有表名

正在处理您的问题...
✅ 查询成功

问题: 显示所有表名
生成的SQL查询:
```sql
SELECT TABLE_NAME FROM INFORMATION_SCHEMA.TABLES WHERE TABLE_TYPE = 'BASE TABLE'
```

分析结果: 数据库中包含以下表：users, orders, products...
```

### 编程方式使用

```python
import asyncio
from database_mcp.client.mcp_client import query_database

async def main():
    # 处理自然语言查询
    result = await query_database("统计每个月的订单数量")
    
    if result["success"]:
        print(f"生成的SQL: {result['generated_sql']}")
        print(f"分析结果: {result['analysis']}")
        print(f"数据行数: {result['data_summary']['total_rows']}")
    else:
        print(f"查询失败: {result['error']}")

asyncio.run(main())
```

## 📚 API文档

### MCP服务器工具

#### `execute_sql_query`
执行SQL查询

**参数：**
- `query` (string): SQL查询语句
- `validate_only` (boolean): 是否只验证不执行

**返回：**
```json
{
  "success": true,
  "query": "SELECT * FROM users",
  "columns": ["id", "name", "email"],
  "rows": [...],
  "row_count": 10
}
```

#### `get_table_info`
获取表结构信息

**参数：**
- `table_name` (string): 表名

#### `list_tables`
列出所有表

#### `validate_sql`
验证SQL语法

### 客户端API

#### `query_database(question)`
处理自然语言查询

**参数：**
- `question` (string): 自然语言问题

**返回：**
```python
{
    "success": True,
    "question": "用户问题",
    "generated_sql": "生成的SQL",
    "sql_explanation": "SQL解释",
    "query_result": {...},
    "analysis": "AI分析结果",
    "data_summary": {...}
}
```

## 🔧 配置选项

### 数据库配置

| 参数 | 说明 | 默认值 |
|------|------|--------|
| `DB_SERVER` | 数据库服务器地址 | localhost |
| `DB_PORT` | 数据库端口 | 1433 |
| `DB_NAME` | 数据库名称 | master |
| `DB_USERNAME` | 用户名 | sa |
| `DB_PASSWORD` | 密码 | - |
| `DB_DRIVER` | ODBC驱动 | ODBC Driver 17 for SQL Server |

### AI配置

| 参数 | 说明 | 默认值 |
|------|------|--------|
| `OPENAI_API_KEY` | OpenAI API密钥 | - |
| `OPENAI_BASE_URL` | API基础URL | https://api.openai.com/v1 |
| `OPENAI_MODEL` | 使用的模型 | gpt-3.5-turbo |

### 日志配置

| 参数 | 说明 | 默认值 |
|------|------|--------|
| `LOG_LEVEL` | 日志级别 | INFO |
| `LOG_FILE` | 日志文件路径 | logs/database_mcp.log |

## 🧪 运行测试

```bash
# 运行所有测试
pytest

# 运行特定测试文件
pytest tests/test_database.py

# 运行测试并显示覆盖率
pytest --cov=database_mcp

# 运行测试并生成HTML覆盖率报告
pytest --cov=database_mcp --cov-report=html
```

## 📖 示例

### 基本使用示例

```bash
python examples/basic_usage.py
```

### 高级使用示例

```bash
python examples/advanced_usage.py
```

## 🔒 安全注意事项

1. **SQL注入防护**：系统会自动检查和阻止危险的SQL操作
2. **只读查询**：默认只允许SELECT查询，禁止INSERT、UPDATE、DELETE等操作
3. **连接安全**：使用加密连接和证书验证
4. **API密钥保护**：确保OpenAI API密钥的安全存储

## 🐛 故障排除

### 常见问题

#### 1. 数据库连接失败
- 检查数据库服务器是否运行
- 验证连接参数是否正确
- 确认ODBC驱动已正确安装
- 检查防火墙设置

#### 2. ODBC驱动问题
```bash
# 查看已安装的ODBC驱动
odbcinst -q -d
```

#### 3. AI功能不可用
- 检查OpenAI API密钥是否正确配置
- 验证网络连接是否正常
- 确认API配额是否充足

#### 4. 权限问题
- 确保数据库用户有足够的查询权限
- 检查表和视图的访问权限

### 调试模式

启用详细日志：

```bash
export LOG_LEVEL=DEBUG
python -m database_mcp.client.client
```

## 🤝 贡献指南

1. Fork项目
2. 创建功能分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 开启Pull Request

## 📄 许可证

本项目采用MIT许可证 - 查看 [LICENSE](LICENSE) 文件了解详情

## 🙏 致谢

- [MCP (Model Context Protocol)](https://github.com/modelcontextprotocol) - 核心协议支持
- [OpenAI](https://openai.com/) - AI功能支持
- [Microsoft SQL Server](https://www.microsoft.com/sql-server) - 数据库支持

## 📞 联系方式

如有问题或建议，请通过以下方式联系：

- 提交Issue：[GitHub Issues](https://github.com/your-repo/issues)
- 邮箱：demo@example.com

---

**注意**：这是一个演示项目，请在生产环境中使用前进行充分的测试和安全评估。