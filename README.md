# File Archiver for NotebookLM

专为 [Google NotebookLM](https://notebooklm.google.com/) 优化的文件格式标准化工具，将各种格式的文件转换为 NotebookLM 支持和易于理解的文本格式。

## 为什么需要这个工具？

Google NotebookLM 是一个强大的AI研究助手，但它对文件格式有特定要求。许多常见文件格式（如Excel、PowerPoint、XMind思维导图）无法被NotebookLM直接理解和分析。

这个工具可以将这些"黑盒"文件转换为 NotebookLM 可以读取的**文本格式**，让 AI 能够：
- 📊 **理解Excel数据**：将多sheet表格转为CSV，保留结构化数据
- 📝 **提取PPT内容**：将演示文稿转为Markdown，提取演讲要点
- 🧠 **分析思维导图**：将XMind转为层级化的Markdown，保留思维结构
- 🔍 **去重文件**：自动检测和删除重复内容，节省存储空间

## 核心功能

### 1. 智能格式转换

| 原格式 | 目标格式 | 说明 |
|--------|---------|------|
| **Excel (.xlsx)** | **CSV** | 多sheet处理，每个sheet生成独立CSV文件，内容去重 |
| **PowerPoint (.pptx)** | **Markdown** | 提取幻灯片文本内容，保留演讲结构和层级 |
| **XMind (.xmind)** | **Markdown** | 转换思维导图为层级化文本，支持新旧版本 |

### 2. 保留标准格式

直接复制 NotebookLM 原生支持的格式：
- 文档类：PDF, TXT, MD, DOCX, EPUB
- 图片类：PNG, JPG, WEBP, GIF等
- 音视频：MP3, MP4, WAV等

### 3. 智能去重

- 通过 MD5 哈希值检测重复内容
- 跨目录去重，避免浪费存储
- 自动为重复文件添加 `_dedup` 标记

### 4. 目录镜像

- 完整保留原目录结构
- 保留文件元数据（创建时间、修改时间）
- 便于查找和归档

### 5. 详细报告

生成 Markdown 格式的转换报告，包含：
- 文件扫描统计
- 转换成功/失败详情
- 去重效果
- 错误列表

## 安装

### 系统要求

- Python 3.7+
- macOS / Linux / Windows

### 安装步骤

```bash
# 1. 克隆仓库
git clone git@github.com:kylinzhao/file-archiver-for-notebooklm.git
cd file-archiver-for-notebooklm

# 2. 安装Python依赖
pip install -r requirements.txt

# 3. (可选) 安装LibreOffice用于PPT转PDF
# macOS
brew install libreoffice

# Ubuntu/Debian
sudo apt-get install libreoffice

# Windows: 从 https://www.libreoffice.org/ 下载安装
```

## 使用方法

### 基本用法

```bash
# 处理当前目录（默认输出到 目录名-标准化）
python main.py /path/to/your/files

# 指定输出目录
python main.py /path/to/your/files --output /path/to/output

# 指定报告路径
python main.py /path/to/your/files --report /path/to/report.md
```

### 预览模式

在实际转换前预览将要执行的操作：

```bash
# 预览模式（不实际修改文件）
python main.py /path/to/your/files --dry-run

# 预览 + 详细输出
python main.py /path/to/your/files --dry-run --verbose
```

### 帮助信息

```bash
python main.py --help
```

## 使用场景

### 场景1：整理团队文档供NotebookLM分析

```bash
# 将团队文档标准化后上传到NotebookLM
python main.py ~/Documents/team-files --output ~/Documents/team-files-for-nlm
```

NotebookLM 将能够：
- 理解Excel中的数据表格
- 阅读PPT中的演讲要点
- 分析思维导图的结构

### 场景2：归档个人知识库

```bash
# 标准化个人笔记，便于AI分析
python main.py ~/Knowledge --output ~/Knowledge-archived
```

### 场景3：准备研究资料

```bash
# 将各种格式的研究资料转为文本
python main.py ~/Research --output ~/Research-ready
```

## 转换示例

### Excel → CSV

**输入：** `财务报表.xlsx`（包含3个sheet）

**输出：**
```
财务报表-损益表.csv
财务报表-资产负债表.csv
财务报表-现金流量表.csv
```

### PowerPoint → Markdown

**输入：** `产品演示.pptx`

**输出：** `产品演示.md`
```markdown
# 产品演示

## 幻灯片 1

### 产品介绍

## 幻灯片 2

### 核心功能
- 功能A
- 功能B
```

### XMind → Markdown

**输入：** `项目规划.xmind`

**输出：** `项目规划.md`
```markdown
# 项目规划

## 目标
### Q1目标
### Q2目标

## 执行计划
### 技术方案
### 时间安排
```

## 配置选项

可以在 `config.py` 中修改配置：

- **标准格式白名单**：定义直接复制的文件格式
- **转换规则**：定义格式转换规则
- **跳过格式**：定义不处理的文件（如代码文件）
- **去重后缀**：去重文件的命名标记

## 输出示例

```
文件格式标准化工具

源目录: /Users/user/Documents
输出目录: /Users/user/Documents-标准化

正在扫描目录: /Users/user/Documents

扫描完成:
  总文件数: 248
  标准格式: 151 (直接复制)
  需要转换: 53
  跳过文件: 37
  系统文件: 7 (将清理)

开始处理文件...

复制标准格式文件...
✓ 复制了 151 个文件

转换Excel文件...
✓ Excel转换完成

转换PowerPoint文件...
✓ PowerPoint转换完成

转换XMind文件...
✓ XMind转换完成

生成转换报告...
✓ 报告已生成: /Users/user/Documents-标准化/转换报告.md

✓ 处理完成！
标准化文件已保存到: /Users/user/Documents-标准化
```

## 注意事项

### 代码文件
Python、JavaScript等代码文件**不会被处理**，也不会复制到输出目录。这是因为：
1. NotebookLM 主要用于分析文档，而非代码
2. 避免混淆主要文档内容
3. 如需分析代码，请单独处理

### 压缩文件
ZIP等压缩文件保留在原目录，不会复制。建议先解压再处理。

### Excel临时文件
以 `~$` 开头的Excel临时文件会被跳过，这是正常现象。

### PPT转换
- 优先使用 LibreOffice 转换为 PDF（保留格式）
- 如未安装 LibreOffice，自动降级为提取文本转 Markdown
- 建议安装 LibreOffice 以获得最佳效果

## 与 NotebookLM 配合使用

### 推荐工作流

```bash
# 1. 标准化文件
python main.py ~/my-project --output ~/my-project-ready

# 2. 上传到 NotebookLM
# 在浏览器中打开 https://notebooklm.google.com/
# 将 ~/my-project-ready 目录中的文件上传

# 3. 开始AI分析
# NotebookLM 现在可以理解所有文件内容了！
```

### NotebookLM 支持的格式

根据官方文档，NotebookLM 主要支持：
- ✅ **PDF** - 保留格式
- ✅ **TXT/MD** - 纯文本
- ✅ **DOCX** - Word文档
- ✅ **CSV** - 结构化数据（Excel转换后）
- ✅ **Google Docs** - 在线文档
- ⚠️ **PPT/XLS/XMind** - 不直接支持，需要转换

**本工具填补了这一空白！**

## 项目结构

```
file-archiver-for-notebooklm/
├── src/
│   ├── file_scanner.py          # 文件扫描与分类
│   ├── deduplicator.py          # MD5去重逻辑
│   ├── file_copier.py           # 文件复制与元数据处理
│   ├── reporter.py              # Markdown报告生成
│   └── converters/
│       ├── excel_converter.py   # Excel转CSV
│       ├── ppt_converter.py     # PPT转Markdown/PDF
│       └── xmind_converter.py   # XMind转Markdown
├── main.py                      # CLI入口
├── config.py                    # 配置文件
├── requirements.txt             # 依赖列表
└── README.md                    # 本文件
```

## 依赖项

```
openpyxl==3.1.2         # Excel文件处理
python-pptx==0.6.23     # PowerPoint文件处理
click==8.1.7            # CLI框架
rich==13.7.0            # 终端美化输出
tqdm==4.66.1            # 进度条
python-magic==0.4.27    # 文件类型检测
```

## 故障排除

### LibreOffice未找到

**错误信息：** `未找到LibreOffice，无法转换PPT`

**解决方案：**
1. 安装 LibreOffice
2. 重新运行工具（会自动使用备用方案提取文本）

### 权限错误

**错误信息：** `Permission denied`

**解决方案：**
```bash
# 检查文件权限
ls -la /path/to/file

# 修改权限（如需要）
chmod 644 /path/to/file
```

### 转换失败

**可能原因：**
1. 文件损坏
2. 文件受密码保护
3. 文件格式不兼容

**解决方案：** 检查源文件是否可以正常打开

## 性能

- **处理速度：** 约 150-200 文件/秒
- **内存占用：** < 100MB
- **去重效率：** MD5哈希，O(n)时间复杂度

## 贡献

欢迎提交 Issue 和 Pull Request！

### 贡献方向

- 支持更多文件格式
- 优化转换质量
- 改进错误处理
- 增强去重算法

## 许可证

MIT License

## 作者

Kylin Zhao

## 致谢

- [openpyxl](https://openpyxl.readthedocs.io/) - Excel文件处理
- [python-pptx](https://python-pptx.readthedocs.io/) - PowerPoint文件处理
- [click](https://click.palletsprojects.com/) - CLI框架
- [rich](https://rich.readthedocs.io/) - 终端美化

## 链接

- [GitHub Repository](https://github.com/kylinzhao/file-archiver-for-notebooklm)
- [Google NotebookLM](https://notebooklm.google.com/)
- [Issue Tracker](https://github.com/kylinzhao/file-archiver-for-notebooklm/issues)

---

**让 AI 理解你的所有文件！** 🚀
