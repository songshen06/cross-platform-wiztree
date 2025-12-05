# 贡献指南

感谢你对 Cross-Platform WizTree 项目的关注！我们欢迎所有形式的贡献。

## 🤝 如何贡献

### 🐛 报告 Bug

在报告 Bug 之前，请：

1. 检查 [已有 Issues](https://github.com/yourusername/cross-platform-wiztree/issues)
2. 确保使用的是最新版本
3. 尝试在不同的环境中重现问题

报告 Bug 时，请包含：

- **操作系统和版本** (例如：Windows 11, macOS 13.0, Ubuntu 22.04)
- **Python 版本** (例如：Python 3.9.7)
- **重现步骤**
- **预期行为**
- **实际行为**
- **错误信息** (如果有)
- **相关截图** (如果有)

### 💡 功能建议

提出新功能时，请：

1. 检查 [已有 Issues](https://github.com/yourusername/cross-platform-wiztree/issues)
2. 详细描述功能需求
3. 说明为什么这个功能有用
4. 考虑实现方案

### 🔧 代码贡献

#### 开发环境设置

1. **Fork 仓库**
   ```bash
   git clone https://github.com/YOUR_USERNAME/cross-platform-wiztree.git
   cd cross-platform-wiztree
   ```

2. **创建虚拟环境**
   ```bash
   python -m venv venv
   source venv/bin/activate  # Linux/macOS
   # 或
   venv\Scripts\activate     # Windows
   ```

3. **安装依赖**
   ```bash
   pip install -r requirements.txt
   pip install -r requirements-dev.txt  # 如果有开发依赖
   ```

4. **运行测试**
   ```bash
   python test_functionality.py
   python test_cross_platform.py
   ```

#### 代码规范

我们遵循以下代码规范：

- **Python**: PEP 8
- **类型提示**: 使用 Python 3.7+ 的类型提示
- **文档字符串**: Google 风格
- **变量命名**: snake_case
- **类命名**: PascalCase

```python
def scan_directory(path: str, max_depth: int = 10) -> ScanResult:
    """扫描指定目录并返回结果.

    Args:
        path: 要扫描的目录路径
        max_depth: 最大扫描深度

    Returns:
        包含扫描结果的 ScanResult 对象

    Raises:
        FileNotFoundError: 当目录不存在时
        PermissionError: 当没有读取权限时
    """
    pass
```

#### 提交规范

提交信息格式：

```
type(scope): description

[optional body]

[optional footer]
```

类型：
- `feat`: 新功能
- `fix`: Bug 修复
- `docs`: 文档更新
- `style`: 代码格式化
- `refactor`: 代码重构
- `test`: 测试相关
- `chore`: 构建过程或辅助工具的变动

示例：
```
feat(ui): add dark mode support

- Add theme switching functionality
- Update color scheme for charts
- Add user preference storage

Closes #123
```

#### Pull Request 流程

1. **创建分支**
   ```bash
   git checkout -b feature/your-feature-name
   # 或
   git checkout -b fix/issue-number
   ```

2. **开发功能**
   - 编写代码
   - 添加测试
   - 更新文档

3. **运行测试**
   ```bash
   python test_functionality.py
   python test_cross_platform.py
   python test_ui.py
   ```

4. **提交更改**
   ```bash
   git add .
   git commit -m "feat: add new feature"
   git push origin feature/your-feature-name
   ```

5. **创建 Pull Request**
   - 使用清晰的标题和描述
   - 链接相关的 Issues
   - 添加截图（如果适用）
   - 确保 CI 通过

### 📝 文档贡献

我们欢迎以下类型的文档贡献：

- README.md 改进
- 代码注释完善
- 使用指南更新
- API 文档编写
- 示例代码添加

### 🧪 测试贡献

测试是项目质量的重要保证：

#### 运行现有测试
```bash
python test_functionality.py
python test_cross_platform.py
python test_ui.py
```

#### 编写新测试

测试文件命名规范：
- 功能测试：`test_*.py`
- 单元测试：`test_*.py`

示例测试：
```python
def test_scanner_functionality():
    """测试扫描器基本功能"""
    scanner = FileScanner()
    result = scanner.scan_directory(".", max_depth=1)

    assert result is not None
    assert result.scan_time >= 0
    assert isinstance(result.total_files, int)
```

## 🎯 开发重点

我们特别欢迎以下方面的贡献：

### 🔧 性能优化
- 更快的扫描算法
- 内存使用优化
- UI 响应性改进
- 大文件处理优化

### 🎨 界面改进
- 深色模式支持
- 更多主题选项
- 自定义布局
- 更好的用户体验

### 📊 功能增强
- 导出功能 (CSV, JSON, PDF)
- 重复文件检测
- 文件预览功能
- 网络目录支持
- 扫描结果对比

### 🌍 平台支持
- 更多 Linux 发行版测试
- 移动平台适配
- 容器化部署

## 📋 检查清单

提交 Pull Request 前，请确保：

- [ ] 代码遵循项目规范
- [ ] 添加了必要的测试
- [ ] 所有测试通过
- [ ] 更新了相关文档
- [ ] 提交信息清晰规范
- [ ] 没有引入新的依赖（除非必要）
- [ ] 兼容目标平台

## 🏆 贡献者认可

所有贡献者都会在项目中得到认可：

- GitHub 贡献者列表
- README 中的致谢
- Release notes 中的提及
- 特殊贡献徽章（未来计划）

## 📞 联系方式

如有疑问，欢迎联系：

- 📧 Email: your.email@example.com
- 💬 GitHub Issues: [创建新 Issue](https://github.com/yourusername/cross-platform-wiztree/issues/new)
- 💭 GitHub Discussions: [参与讨论](https://github.com/yourusername/cross-platform-wiztree/discussions)

## 🙏 感谢

感谢所有为这个项目做出贡献的开发者和用户！你们的参与让这个项目变得更好。

---

**记住：没有贡献是太小或太大的！每一个帮助都很重要。** 🌟