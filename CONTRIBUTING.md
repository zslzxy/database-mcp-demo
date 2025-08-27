# 贡献指南

感谢您对Database MCP Demo项目的关注！我们欢迎各种形式的贡献。

## 🤝 如何贡献

### 报告问题

如果您发现了bug或有功能建议，请：

1. 检查[现有issues](https://github.com/your-repo/issues)确保问题未被报告
2. 创建新的issue，包含：
   - 清晰的标题和描述
   - 重现步骤（如果是bug）
   - 期望的行为
   - 实际的行为
   - 环境信息（操作系统、Python版本等）
   - 相关的日志或错误信息

### 提交代码

1. **Fork项目**
   ```bash
   git clone https://github.com/your-username/database-mcp-demo.git
   cd database-mcp-demo
   ```

2. **创建功能分支**
   ```bash
   git checkout -b feature/your-feature-name
   ```

3. **设置开发环境**
   ```bash
   pip install -e ".[dev]"
   ```

4. **进行更改**
   - 遵循代码风格指南
   - 添加必要的测试
   - 更新文档

5. **运行测试**
   ```bash
   pytest
   black src/ tests/
   flake8 src/ tests/
   ```

6. **提交更改**
   ```bash
   git add .
   git commit -m "feat: add your feature description"
   ```

7. **推送到分支**
   ```bash
   git push origin feature/your-feature-name
   ```

8. **创建Pull Request**

## 📝 代码风格

### Python代码风格

- 使用[Black](https://black.readthedocs.io/)进行代码格式化
- 使用[flake8](https://flake8.pycqa.org/)进行代码检查
- 遵循[PEP 8](https://www.python.org/dev/peps/pep-0008/)规范
- 使用类型提示（Type Hints）

### 提交信息格式

使用[Conventional Commits](https://www.conventionalcommits.org/)格式：

```
<type>[optional scope]: <description>

[optional body]

[optional footer(s)]
```

类型包括：
- `feat`: 新功能
- `fix`: 修复bug
- `docs`: 文档更新
- `style`: 代码格式化
- `refactor`: 代码重构
- `test`: 测试相关
- `chore`: 构建过程或辅助工具的变动

示例：
```
feat(client): add natural language query support

Add support for converting natural language questions to SQL queries
using OpenAI API integration.

Closes #123
```

## 🧪 测试

### 运行测试

```bash
# 运行所有测试
pytest

# 运行特定测试文件
pytest tests/test_database.py

# 运行测试并显示覆盖率
pytest --cov=database_mcp --cov-report=html
```

### 编写测试

- 为新功能添加单元测试
- 确保测试覆盖率不降低
- 使用有意义的测试名称
- 测试文件命名为`test_*.py`

### 测试指南

```python
import pytest
from unittest.mock import Mock, patch

class TestYourFeature:
    @pytest.fixture
    def sample_data(self):
        return {"key": "value"}
    
    def test_your_function(self, sample_data):
        # 测试逻辑
        assert your_function(sample_data) == expected_result
    
    @pytest.mark.asyncio
    async def test_async_function(self):
        # 异步测试
        result = await async_function()
        assert result is not None
```

## 📚 文档

### 更新文档

- 更新README.md（如果添加新功能）
- 添加或更新API文档
- 更新CHANGELOG.md
- 添加代码注释和docstring

### 文档风格

```python
def your_function(param1: str, param2: int) -> bool:
    """
    函数的简短描述
    
    Args:
        param1: 参数1的描述
        param2: 参数2的描述
        
    Returns:
        返回值的描述
        
    Raises:
        ValueError: 异常情况的描述
    """
    pass
```

## 🔍 代码审查

### 审查清单

- [ ] 代码遵循项目风格指南
- [ ] 包含适当的测试
- [ ] 文档已更新
- [ ] 提交信息清晰
- [ ] 没有引入破坏性更改（除非有充分理由）
- [ ] 性能影响已考虑
- [ ] 安全性已考虑

### 审查过程

1. 自动化检查通过（CI/CD）
2. 至少一个维护者审查
3. 解决所有反馈
4. 合并到主分支

## 🚀 发布流程

### 版本号规则

遵循[语义化版本](https://semver.org/)：

- `MAJOR.MINOR.PATCH`
- MAJOR: 不兼容的API更改
- MINOR: 向后兼容的功能添加
- PATCH: 向后兼容的bug修复

### 发布步骤

1. 更新版本号
2. 更新CHANGELOG.md
3. 创建发布标签
4. 发布到PyPI（如适用）

## 💡 开发提示

### 设置开发环境

```bash
# 克隆项目
git clone https://github.com/your-repo/database-mcp-demo.git
cd database-mcp-demo

# 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Linux/Mac
# 或
venv\Scripts\activate  # Windows

# 安装开发依赖
pip install -e ".[dev]"

# 配置pre-commit钩子（可选）
pre-commit install
```

### 调试技巧

```python
# 使用loguru进行调试
from loguru import logger

logger.debug("Debug information")
logger.info("General information")
logger.warning("Warning message")
logger.error("Error message")

# 设置断点
import pdb; pdb.set_trace()
```

### 常用命令

```bash
# 代码格式化
black src/ tests/

# 代码检查
flake8 src/ tests/

# 类型检查
mypy src/

# 运行示例
python examples/basic_usage.py

# 启动服务器
python -m database_mcp.server.server

# 启动客户端
python -m database_mcp.client.client
```

## 📞 获取帮助

如果您需要帮助：

1. 查看[文档](README.md)
2. 搜索[现有issues](https://github.com/your-repo/issues)
3. 创建新的issue
4. 联系维护者

## 🙏 致谢

感谢所有贡献者的努力！您的贡献使这个项目变得更好。

---

再次感谢您的贡献！🎉