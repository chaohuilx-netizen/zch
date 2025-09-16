# CHM文件转换工具

这是一个功能强大的CHM（Compiled HTML Help）文件转换工具，支持转换为TXT、HTML和完整网站三种格式，提供命令行和图形界面两种使用方式。

## 功能特点

- ✅ 支持CHM文件解析和内容提取
- ✅ 自动检测文件编码
- ✅ 支持TXT、HTML和网站三种输出格式
- ✅ TXT格式：HTML内容转换为纯文本，保留文件结构和层次
- ✅ HTML格式：保留原始样式、链接和图片，生成可浏览的网页
- ✅ 网站格式：生成完整网站，包含详细索引、搜索功能、图片正常显示
- ✅ 支持单个文件和批量处理
- ✅ 图形界面和命令行两种模式
- ✅ 详细的转换日志
- ✅ 错误处理和异常恢复

## 安装要求

- Python 3.6 或更高版本
- macOS/Linux/Windows 系统

## 快速开始

### 1. 自动安装

```bash
python3 install.py
```

### 2. 手动安装

```bash
# 安装依赖包
pip3 install -r requirements.txt

# 测试安装
python3 chm_to_txt.py --help
```

## 使用方法

### 命令行版本

```bash
# 转换为TXT格式（默认）
python3 chm_to_txt.py input.chm

# 转换为HTML格式
python3 chm_to_txt.py input.chm -f html

# 指定输出文件/目录
python3 chm_to_txt.py input.chm -o output.txt
python3 chm_to_txt.py input.chm -f html -o output_html

# 查看帮助
python3 chm_to_txt.py --help
```

### HTML转换专用工具

```bash
# 使用专门的HTML转换工具
python3 chm_to_html.py input.chm -o output_html
```

### 网站生成专用工具

```bash
# 生成完整网站
python3 chm_to_website.py input.chm -o output_website
```

### 图形界面版本

```bash
python3 chm_to_txt_gui.py
```

或者双击桌面快捷方式（如果已创建）。

## 文件说明

- `chm_to_txt.py` - 命令行版本主程序（支持TXT和HTML输出）
- `chm_to_html.py` - HTML转换专用工具
- `chm_to_website.py` - 网站生成专用工具
- `chm_to_txt_gui.py` - 图形界面版本
- `chm_to_txt_simple.py` - 简化交互版本（支持所有格式）
- `requirements.txt` - 依赖包列表
- `install.py` - 自动安装脚本
- `README.md` - 使用说明

## 依赖包

- `chardet` - 字符编码检测
- `beautifulsoup4` - HTML解析
- `lxml` - XML/HTML解析器
- `p7zip` - CHM文件提取（通过系统命令调用）

## 使用示例

### 转换单个文件

```bash
python3 chm_to_txt.py "技术文档.chm"
```

输出文件将自动命名为 `技术文档.txt`

### 批量转换

```bash
# 使用shell脚本批量处理
for file in *.chm; do
    python3 chm_to_txt.py "$file"
done
```

## 输出格式

### TXT格式
转换后的TXT文件包含：
1. 文件头信息（源文件路径、转换时间等）
2. 按原始文件结构组织的内容
3. 每个HTML文件的内容以 `=== 文件名 ===` 分隔
4. 纯文本格式，去除HTML标签

### HTML格式
转换后的HTML文件包含：
1. 完整的HTML网页结构
2. 保留原始样式和格式
3. 可点击的链接和导航
4. 嵌入的图片和资源文件
5. 自动生成的索引页面（index.html）
6. 响应式设计，支持各种设备浏览
7. 分类的资源文件（css/、js/、images/目录）

### 网站格式
转换后的网站包含：
1. 完整的主页（index.html）包含文档概览和统计信息
2. 详细的文档目录和页面索引
3. 全文搜索功能，支持关键词搜索
4. 响应式设计，适配各种设备
5. 美观的现代化界面设计
6. 完整的资源文件管理（assets/目录）
7. 平滑滚动和导航高亮
8. 所有图片和样式文件正常显示
9. 可独立部署的静态网站

## 故障排除

### 常见问题

1. **"CHM库导入失败"**
   - 确保已安装所有依赖包：`pip3 install -r requirements.txt`

2. **"CHM文件解析失败"**
   - 检查CHM文件是否损坏
   - 尝试用其他CHM文件测试

3. **"编码错误"**
   - 工具会自动检测编码，如果仍有问题，可能是文件本身的问题

4. **"没有提取到内容"**
   - CHM文件可能为空或格式特殊
   - 检查CHM文件是否包含HTML内容

### 调试模式

使用 `-v` 参数获取详细输出：

```bash
python3 chm_to_txt.py -v input.chm
```

## 技术细节

### CHM文件结构

CHM文件是微软开发的帮助文件格式，内部包含：
- HTML文件
- 图像资源
- 索引和目录信息
- 样式表

### 转换过程

#### TXT转换：
1. 使用 `7z` 命令提取CHM文件
2. 遍历内部文件列表
3. 提取HTML和文本文件
4. 检测文件编码
5. 使用BeautifulSoup解析HTML
6. 转换为纯文本格式
7. 合并所有内容并输出

#### HTML转换：
1. 使用 `7z` 命令提取CHM文件
2. 扫描并分类所有资源文件（HTML、CSS、JS、图片）
3. 复制资源文件到对应目录
4. 处理HTML文件，修复相对路径链接
5. 添加导航和样式
6. 生成索引页面
7. 创建完整的可浏览网站

#### 网站转换：
1. 使用 `7z` 命令提取CHM文件
2. 扫描并分类所有资源文件
3. 分析HTML文件结构和内容
4. 提取页面标题和主要内容
5. 创建网站结构数据
6. 生成响应式网站模板
7. 实现搜索功能和导航
8. 优化图片和资源文件路径
9. 创建完整的静态网站

## 许可证

本项目采用MIT许可证，详见LICENSE文件。

## 贡献

欢迎提交Issue和Pull Request来改进这个工具。

## 更新日志

### v3.0.0
- 新增网站格式输出支持
- 生成完整静态网站
- 实现详细索引和搜索功能
- 响应式设计和现代化界面
- 完整的资源文件管理
- 支持独立部署

### v2.0.0
- 新增HTML格式输出支持
- 保留原始样式和链接
- 自动生成索引页面
- 支持资源文件分类管理
- 响应式网页设计

### v1.0.0
- 初始版本
- 支持CHM到TXT转换
- 命令行和图形界面支持
- 自动编码检测
- HTML到文本转换

