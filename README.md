# 摘要 (ZhaiYao) - 小说文本分析工具

基于 [Google LangExtract](https://github.com/google/langextract) 的智能小说文本分析工具，使用大语言模型从小说文本中提取关键信息。

## 项目简介

摘要是一个专门用于分析小说文本的工具，能够自动从 `.txt` 格式的小说文件中提取以下关键信息：

- **人物角色**：主要人物及其特征
- **形象描写**：人物外貌、性格等描述
- **主要剧情**：故事情节和重要事件
- **写作手法**：修辞手法、叙述技巧等
- **关键词列表**：重要概念和主题词汇

## 快速开始

### 环境要求

- Python 3.10+
- 支持OpenAI兼容API的服务（如自定义API或Gemini API）

### 环境设置

1. **创建虚拟环境**（推荐）：
```bash
python3 -m venv venv
source venv/bin/activate  # Linux/Mac
# 或 venv\Scripts\activate  # Windows
```

2. **安装依赖**：
```bash
# 使用华为镜像源加速（国内推荐）
pip install -i https://repo.huaweicloud.com/repository/pypi/simple -r requirements.txt

# 安装最新版LangExtract（支持自定义base_url）
pip install git+https://github.com/google/langextract.git
```

### 配置环境

复制环境配置模板：
```bash
cp .env.example .env
```

编辑 `.env` 文件，配置您的API信息：
```env
# API配置
GEMINI_API_KEY=your_api_key_here
GEMINI_MODEL=gemini-2.5-flash-nothinking
GEMINI_BASE_URL=https://api.ephone.ai/v1

# 处理配置
MAX_WORKERS=3
MAX_CHAR_BUFFER=1500
EXTRACTION_PASSES=2

# 输出配置
OUTPUT_DIR=output
OUTPUT_FORMAT=all  # 支持: json, md, txt, all
```

### 使用方法

```bash
# 激活虚拟环境
source venv/bin/activate

# 分析单个文件
python main.py /path/to/novel.txt

# 分析整个目录
python main.py /path/to/novels/directory

# 详细输出模式
python main.py /path/to/novels/ --verbose

# 试运行（只显示将要处理的文件）
python main.py /path/to/novels/ --dry-run
```

工具会：
1. 自动识别并处理GBK/GB2312/UTF-8编码的中文文件
2. 使用配置的语言模型分析每个文件
3. 同时生成JSON和Markdown格式的分析报告
4. JSON文件保存到 `output/json_output/` 目录
5. Markdown文件保存到 `output/` 目录
6. 按源目录结构组织输出文件
7. 以提取的主要简介作为文件名

## 技术选型

- **核心框架**：[LangExtract](https://github.com/google/langextract) - Google 开源的结构化信息提取库
- **语言模型**：支持OpenAI兼容API的任何模型
- **编程语言**：Python 3.10+
- **配置管理**：python-dotenv
- **编码支持**：UTF-8, GBK, GB2312自动识别

## 项目结构

```
zhaiyao/
├── README.md              # 项目说明文档
├── main.py               # 主程序入口
├── requirements.txt      # Python 依赖
├── .env.example         # 环境配置模板
├── .env                 # 环境配置（不纳入版本控制）
├── .gitignore           # Git 忽略文件
├── venv/                # Python虚拟环境（不纳入版本控制）
├── src/                 # 源代码目录
│   ├── __init__.py
│   ├── analyzer.py      # 文本分析核心逻辑
│   ├── extractor.py     # 信息提取器
│   ├── formatter.py     # 输出格式化
│   └── utils.py         # 工具函数
├── output/              # Markdown格式输出目录
│   └── json_output/     # JSON格式输出目录
├── tests/               # 测试用例
└── examples/            # 示例文件
```

## 项目进度

### 第一阶段：项目基础 ✅
- [x] 项目初始化和 Git 仓库创建
- [x] README 文档和项目结构规划
- [x] 环境配置和依赖管理
- [x] 虚拟环境设置和华为镜像源配置

### 第二阶段：核心功能开发 ✅
- [x] 基于 LangExtract 的文本分析器实现
- [x] 小说特定的信息提取模板设计
- [x] 多文件批处理功能
- [x] 支持自定义OpenAI兼容API

### 第三阶段：输出和优化 ✅
- [x] 按目录结构组织的输出系统
- [x] 智能文件命名（基于内容摘要）
- [x] 多格式输出（JSON + Markdown）
- [x] 多编码支持（UTF-8, GBK, GB2312）
- [x] 性能优化和错误处理

### 第四阶段：测试和完善 🚧
- [x] 基本功能测试
- [x] 多编码文件测试
- [ ] 单元测试和集成测试
- [ ] 性能基准测试

## 注意事项

- **API配额**：确保API密钥有足够的配额，大文件分析会消耗较多tokens
- **模型选择**：推荐使用 `gemini-2.5-flash-nothinking` 或类似模型平衡速度和成本
- **文件覆盖**：输出文件会覆盖同名文件，请注意备份重要数据
- **编码支持**：自动识别UTF-8、GBK、GB2312编码，无需手动转换
- **虚拟环境**：强烈建议使用虚拟环境避免依赖冲突
- **网络环境**：国内用户建议使用代理或镜像源加速依赖安装

## 输出格式说明

### JSON格式 (`output/json_output/`)
- 结构化数据，便于程序处理
- 包含完整的元数据和统计信息
- 支持进一步的数据分析和处理

### Markdown格式 (`output/`)
- 人类友好的阅读格式
- 包含emoji图标和表格
- 适合直接查看和分享

## 参考链接

- [LangExtract 官方文档](https://github.com/google/langextract)
- [LangExtract 最新版本](https://github.com/google/langextract/tree/master) - 支持自定义base_url
- [华为云PyPI镜像](https://repo.huaweicloud.com/repository/pypi/simple)
