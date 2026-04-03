
# 📚 Academic Literature Review Agent

一个基于 DeepSeek API 和 arXiv 的智能文献综述生成工具，自动搜索相关论文并生成中英文双语文献综述。

## ✨ 特性

- 🔍 **智能论文搜索** - 通过 arXiv API 自动搜索相关学术论文
- 📊 **信息提取** - 自动提取论文的研究问题、方法、关键发现等
- ✍️ **综述生成** - 使用 DeepSeek 生成高质量的英文文献综述
- 🌐 **中文翻译** - 自动将综述翻译成中文，支持中英文对照
- 💾 **多格式输出** - 支持 Markdown 和 JSON 格式，便于阅读和分享

## 🏗️ 项目结构

```
paper_review_agent/
├── main.py                          # 主程序入口（生成文献综述）
├── translate_review.py              # 独立翻译工具
├── requirements.txt                 # Python 依赖包列表
├── .env.example                     # 环境变量示例文件
├── .gitignore                       # Git 忽略文件配置
├── README.md                        # 项目文档
│
├── agents/                          # Agent 模块目录
│   ├── __init__.py
│   ├── search_agent.py              # 论文搜索 Agent
│   ├── extract_agent.py             # 信息提取 Agent
│   ├── review_agent.py              # 综述生成 Agent
│   └── translate_agent.py           # 翻译 Agent
│
├── config/                          # 配置模块目录
│   ├── __init__.py
│   └── settings.py                  # 配置文件（API密钥等）
│
├── utils/                           # 工具模块目录
│   ├── __init__.py
│   └── arxiv_client.py              # arXiv API 客户端封装
│
└── output/                          # 输出目录（自动创建）
    ├── review_*_EN_*.md             # 英文综述
    ├── review_*_ZH_*.md             # 中文综述
    ├── review_*_BILINGUAL_*.md      # 双语对照
    └── papers_*_*.json              # 论文列表
```

## 🚀 快速开始

### 1. 环境要求

- Python 3.8+
- pip 包管理器

### 2. 安装依赖

```bash
# 克隆项目
git clone https://github.com/yourusername/paper_review_agent.git
cd paper_review_agent

# 安装依赖包
pip install -r requirements.txt
```

### 3. 配置 API Key

1. 注册 [DeepSeek](https://platform.deepseek.com/) 账号并获取 API Key
2. 复制环境变量示例文件：

```bash
cp .env.example .env
```

3. 编辑 `.env` 文件，填入你的 API Key：

```
DEEPSEEK_API_KEY=sk-xxxxxxxxxxxxxxxxxxxxxxxx
```

### 4. 运行程序

```bash
# 运行主程序（生成文献综述）
python main.py

# 或运行翻译工具（翻译已生成的综述）
python translate_review.py
```

## 📖 使用说明

### 生成文献综述

1. 运行 `python main.py`
2. 输入研究方向（例如：`Large Language Model Reasoning`）
3. 设置参数：
   - 论文数量（默认10篇）
   - 是否生成中文翻译
   - 年份范围（可选）
4. 等待程序自动完成搜索、提取、生成和翻译
5. 结果保存在 `output/` 目录

### 交互示例

```
======================================================================
📚 学术文献综述Agent (双语版)
   基于DeepSeek API + arXiv搜索
   支持中英文双语输出
======================================================================

请输入研究方向 (例如: 'Large Language Model Reasoning'):
> Large Language Model Reasoning

最多使用多少篇论文? (默认10, 推荐8-12):
> 10

是否生成中文翻译? (y/n, 默认y):
> y

是否限制年份范围? (y/n, 默认n):
> y
起始年份 (如2020): 2023
结束年份 (如2025): 2025

======================================================================
📖 研究方向: Large Language Model Reasoning
📊 最大论文数: 10
🌐 中文翻译: 是
📅 年份范围: (2023, 2025)
======================================================================

确认开始生成综述? (y/n): y
```

### 输出文件说明

运行后会生成以下文件：

| 文件 | 说明 |
|------|------|
| `review_*_EN_*.md` | 英文文献综述 |
| `review_*_ZH_*.md` | 中文翻译版本 |
| `review_*_BILINGUAL_*.md` | 中英文对照版本 |
| `papers_*_*.json` | 论文详细信息（JSON格式） |

### 翻译已有综述

```bash
python translate_review.py
```

选择模式：
1. 翻译单个文件
2. 批量翻译所有英文综述

## 📝 生成的综述结构

生成的文献综述包含以下章节：

1. **Introduction** - 研究背景和意义
2. **Main Research Themes** - 主要研究主题
3. **Methodological Approaches** - 研究方法
4. **Key Findings and Contributions** - 关键发现与贡献
5. **Research Gaps and Future Directions** - 研究空白与未来方向
6. **Conclusion** - 结论
7. **References** - 参考文献

## ⚙️ 配置说明

### 修改搜索参数

编辑 `config/settings.py`：

```python
class Settings:
    DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY")
    DEEPSEEK_API_URL = "https://api.deepseek.com/v1"
    ARXIV_MAX_RESULTS = 50        # 最大搜索结果数
    MAX_PAPERS_FOR_REVIEW = 20    # 最大综述论文数
```

## 🔧 故障排除

### 1. API 连接超时

**问题**: `Response ended prematurely` 错误

**解决方案**:
- 减少论文数量（从15降到8-10）
- 检查网络连接
- 等待几秒后重试

### 2. 找不到文件

**问题**: 文件不存在错误

**解决方案**:
- 检查路径是否正确
- 使用 Tab 键自动补全路径
- 路径不要加引号

### 3. API Key 无效

**问题**: 401 认证错误

**解决方案**:
- 检查 `.env` 文件中的 API Key 是否正确
- 确认 API Key 未过期
- 重新生成 API Key

### 4. 目录树显示异常

**问题**: Markdown 中目录树显示错位

**解决方案**:
- 使用支持 Unicode 的编辑器（VS Code、Typora）
- 确保使用等宽字体（Cascadia Code、Consolas、Fira Code）

## 📦 依赖包

```txt
arxiv>=2.0.0          # arXiv API 客户端
requests>=2.31.0      # HTTP 请求库
python-dotenv>=1.0.0  # 环境变量管理
tqdm>=4.66.0          # 进度条显示
feedparser>=6.0.0     # RSS 解析
```

## 🛠️ 技术栈

- **DeepSeek API** - 大语言模型，用于综述生成和翻译
- **arXiv API** - 学术论文搜索
- **Requests** - HTTP 客户端
- **Python 3.8+** - 开发语言

## 📄 许可证

MIT License

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

### 贡献指南

1. Fork 本仓库
2. 创建你的特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交你的更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 打开一个 Pull Request

## 🙏 致谢

- [DeepSeek](https://www.deepseek.com/) - 提供强大的 API 支持
- [arXiv](https://arxiv.org/) - 提供学术论文数据
- 所有使用和贡献这个项目的开发者

## 📧 联系方式

如有问题或建议，请提交 Issue。

---

**⭐ 如果这个项目对你有帮助，请给个 Star！**