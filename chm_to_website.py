#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CHM文件转换为完整网站工具
支持生成包含详细索引、图片、搜索功能的完整网站
"""

import os
import sys
import json
import shutil
import chardet
import subprocess
import tempfile
from pathlib import Path
from bs4 import BeautifulSoup
import re
from datetime import datetime


class CHMToWebsiteConverter:
    """CHM文件转网站转换器"""
    
    def __init__(self):
        self.chm_file = None
        self.output_dir = None
        self.extracted_files = {}
        self.html_files = []
        self.css_files = []
        self.js_files = []
        self.image_files = []
        self.site_structure = {}
        self.page_titles = {}
        self.page_contents = {}
        
    def detect_encoding(self, data):
        """检测文本编码"""
        try:
            result = chardet.detect(data)
            return result['encoding'] if result['confidence'] > 0.7 else 'utf-8'
        except:
            return 'utf-8'
    
    def extract_chm_with_7zip(self, chm_path, extract_dir):
        """使用7z提取CHM文件"""
        try:
            # 确保输出目录存在
            os.makedirs(extract_dir, exist_ok=True)
            
            # 使用7z提取CHM文件
            cmd = ['7z', 'x', chm_path, f'-o{extract_dir}', '-y']
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode != 0:
                print(f"7z提取失败: {result.stderr}")
                return False
            
            print(f"✅ CHM文件提取成功: {extract_dir}")
            return True
            
        except Exception as e:
            print(f"❌ CHM提取失败: {e}")
            return False
    
    def scan_extracted_files(self, extract_dir):
        """扫描提取的文件并分类"""
        print("正在扫描提取的文件...")
        
        for root, dirs, files in os.walk(extract_dir):
            for file in files:
                file_path = os.path.join(root, file)
                rel_path = os.path.relpath(file_path, extract_dir)
                
                # 分类文件
                if file.lower().endswith('.html') or file.lower().endswith('.htm'):
                    self.html_files.append(rel_path)
                elif file.lower().endswith('.css'):
                    self.css_files.append(rel_path)
                elif file.lower().endswith('.js'):
                    self.js_files.append(rel_path)
                elif file.lower().endswith(('.png', '.jpg', '.jpeg', '.gif', '.bmp', '.svg', '.ico')):
                    self.image_files.append(rel_path)
        
        print(f"📊 文件统计:")
        print(f"   HTML文件: {len(self.html_files)}")
        print(f"   CSS文件: {len(self.css_files)}")
        print(f"   JS文件: {len(self.js_files)}")
        print(f"   图片文件: {len(self.image_files)}")
    
    def process_html_file(self, html_path, extract_dir, output_dir):
        """处理单个HTML文件"""
        try:
            full_path = os.path.join(extract_dir, html_path)
            
            # 读取HTML文件
            with open(full_path, 'rb') as f:
                content = f.read()
            
            encoding = self.detect_encoding(content)
            html_content = content.decode(encoding, errors='ignore')
            
            # 清理重复的HTML结构
            html_content = self.clean_html_structure(html_content)
            
            # 解析HTML
            soup = BeautifulSoup(html_content, 'html.parser')
            
            # 提取标题 - 优先使用h1标题，然后是title标签
            page_title = self.extract_page_title(soup, html_path)
            self.page_titles[html_path] = page_title
            
            # 提取主要内容
            main_content = self.extract_main_content(soup)
            self.page_contents[html_path] = main_content
            
            # 修复相对路径
            self.fix_relative_paths(soup, html_path)
            
            # 添加网站导航
            self.add_site_navigation(soup, html_path)
            
            # 添加网站CSS引用
            self.add_site_css(soup, html_path)
            
            # 保存处理后的HTML
            output_path = os.path.join(output_dir, html_path)
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(str(soup))
                
            return True
            
        except Exception as e:
            print(f"❌ 处理HTML文件失败 {html_path}: {e}")
            return False
    
    def clean_html_structure(self, html_content):
        """清理重复的HTML结构"""
        # 使用正则表达式移除重复的HTML标签
        import re
        
        # 查找所有HTML结构
        html_pattern = r'<html[^>]*>.*?</html>'
        html_matches = re.findall(html_pattern, html_content, re.DOTALL | re.IGNORECASE)
        
        if len(html_matches) <= 1:
            return html_content
        
        # 如果有多个HTML结构，合并它们
        soup = BeautifulSoup(html_matches[0], 'html.parser')
        main_body = soup.find('body')
        
        if main_body:
            # 将其他HTML结构的内容合并到主body中
            for i in range(1, len(html_matches)):
                sub_soup = BeautifulSoup(html_matches[i], 'html.parser')
                sub_body = sub_soup.find('body')
                if sub_body:
                    # 将子body的内容追加到主body中
                    for child in sub_body.children:
                        if hasattr(child, 'name') and child.name:
                            main_body.append(child)
        
        return str(soup)
    
    def extract_page_title(self, soup, html_path):
        """提取页面标题，优先使用h1标题"""
        # 首先尝试找到h1标题
        h1_title = soup.find('h1')
        if h1_title and h1_title.get_text().strip():
            return h1_title.get_text().strip()
        
        # 然后尝试h2标题
        h2_title = soup.find('h2')
        if h2_title and h2_title.get_text().strip():
            return h2_title.get_text().strip()
        
        # 再尝试title标签
        title_tag = soup.find('title')
        if title_tag and title_tag.get_text().strip():
            return title_tag.get_text().strip()
        
        # 最后使用文件名
        return os.path.splitext(os.path.basename(html_path))[0]
    
    def add_site_navigation(self, soup, html_path):
        """为HTML页面添加网站导航"""
        # 计算到根目录的相对路径
        path_depth = len(html_path.split('/')) - 1
        base_path = '../' * path_depth if path_depth > 0 else ''
        
        # 创建导航栏
        nav_html = f"""
        <nav class="site-nav">
            <div class="nav-container">
                <a href="{base_path}index.html" class="nav-home">🏠 首页</a>
                <a href="{base_path}index.html#contents" class="nav-contents">📚 目录</a>
                <a href="{base_path}index.html#search" class="nav-search">🔍 搜索</a>
            </div>
        </nav>
        """
        
        # 在body开始处插入导航
        body = soup.find('body')
        if body:
            nav_soup = BeautifulSoup(nav_html, 'html.parser')
            body.insert(0, nav_soup)
    
    def add_site_css(self, soup, html_path):
        """为HTML页面添加网站CSS引用"""
        # 计算到根目录的相对路径
        path_depth = len(html_path.split('/')) - 1
        base_path = '../' * path_depth if path_depth > 0 else ''
        
        # 查找head标签
        head = soup.find('head')
        if head:
            # 检查是否已经有网站CSS引用
            existing_css = head.find('link', {'href': lambda x: x and 'site.css' in x})
            if not existing_css:
                # 添加网站CSS引用
                css_link = soup.new_tag('link', rel='stylesheet', type='text/css', href=f'{base_path}assets/css/site.css')
                head.append(css_link)
    
    def extract_main_content(self, soup):
        """提取HTML主要内容"""
        # 尝试找到主要内容区域
        main_selectors = [
            'main', 'article', '.content', '#content', 
            '.main-content', '#main-content', 'body'
        ]
        
        for selector in main_selectors:
            element = soup.select_one(selector)
            if element:
                return element.get_text().strip()
        
        # 如果没有找到特定区域，返回body内容
        body = soup.find('body')
        return body.get_text().strip() if body else soup.get_text().strip()
    
    def fix_relative_paths(self, soup, html_path):
        """修复HTML中的相对路径"""
        # 计算相对路径深度
        path_depth = len(html_path.split('/')) - 1
        base_path = '../' * path_depth if path_depth > 0 else ''
        
        # 修复链接 - 智能处理相对路径
        for link in soup.find_all('a', href=True):
            href = link['href']
            if not href.startswith(('http://', 'https://', 'mailto:', '#')):
                if not href.startswith('/'):
                    # 检查是否是HTML文件链接（包括带锚点的链接）
                    if href.lower().endswith(('.htm', '.html')) or '.htm#' in href.lower() or '.html#' in href.lower():
                        # 对于HTML文件，需要检查文件是否存在
                        target_file = href
                        
                        # 分离文件名和锚点
                        anchor = ''
                        if '#' in target_file:
                            target_file, anchor = target_file.split('#', 1)
                            anchor = '#' + anchor
                        
                        # 处理相对路径
                        while target_file.startswith('../'):
                            # 移除 ../
                            target_file = target_file[3:]
                        
                        # 检查目标文件是否在HTML文件列表中
                        if target_file in self.html_files:
                            # 如果目标文件存在，使用正确的相对路径
                            link['href'] = f"{base_path}{target_file}{anchor}"
                        else:
                            # 如果文件不在列表中，尝试查找相似的文件
                            filename = os.path.basename(target_file)
                            found_file = None
                            for html_file in self.html_files:
                                if os.path.basename(html_file) == filename:
                                    found_file = html_file
                                    break
                            
                            if found_file:
                                link['href'] = f"{base_path}{found_file}{anchor}"
                            else:
                                # 如果找不到文件，保持原路径
                                link['href'] = f"{base_path}{href}"
                    else:
                        # 对于其他文件，保持原有路径
                        link['href'] = f"{base_path}{href}"
        
        # 修复图片 - 智能处理图片路径
        for img in soup.find_all('img', src=True):
            src = img['src']
            if not src.startswith(('http://', 'https://', 'data:')):
                if not src.startswith('/'):
                    # 检查图片是否在assets/images目录中
                    img_filename = os.path.basename(src)
                    if img_filename in [os.path.basename(f) for f in self.image_files]:
                        img['src'] = f"{base_path}assets/images/{img_filename}"
                    else:
                        # 保持原有路径
                        img['src'] = f"{base_path}{src}"
        
        # 修复CSS
        for link in soup.find_all('link', href=True):
            href = link['href']
            if not href.startswith(('http://', 'https://')):
                if not href.startswith('/'):
                    css_filename = os.path.basename(href)
                    if css_filename in [os.path.basename(f) for f in self.css_files]:
                        link['href'] = f"{base_path}assets/css/{css_filename}"
                    else:
                        link['href'] = f"{base_path}{href}"
        
        # 修复JS
        for script in soup.find_all('script', src=True):
            src = script['src']
            if not src.startswith(('http://', 'https://')):
                if not src.startswith('/'):
                    js_filename = os.path.basename(src)
                    if js_filename in [os.path.basename(f) for f in self.js_files]:
                        script['src'] = f"{base_path}assets/js/{js_filename}"
                    else:
                        script['src'] = f"{base_path}{src}"
    
    def copy_assets(self, extract_dir, output_dir):
        """复制资源文件到assets目录"""
        print("正在复制资源文件...")
        
        # 创建assets目录结构
        assets_dirs = {
            'css': os.path.join(output_dir, 'assets', 'css'),
            'js': os.path.join(output_dir, 'assets', 'js'),
            'images': os.path.join(output_dir, 'assets', 'images')
        }
        
        for dir_path in assets_dirs.values():
            os.makedirs(dir_path, exist_ok=True)
        
        # 复制CSS文件
        for css_file in self.css_files:
            src = os.path.join(extract_dir, css_file)
            dst = os.path.join(assets_dirs['css'], os.path.basename(css_file))
            shutil.copy2(src, dst)
        
        # 复制JS文件
        for js_file in self.js_files:
            src = os.path.join(extract_dir, js_file)
            dst = os.path.join(assets_dirs['js'], os.path.basename(js_file))
            shutil.copy2(src, dst)
        
        # 复制图片文件
        for img_file in self.image_files:
            src = os.path.join(extract_dir, img_file)
            dst = os.path.join(assets_dirs['images'], os.path.basename(img_file))
            shutil.copy2(src, dst)
        
        print(f"✅ 资源文件复制完成")
    
    def create_site_structure(self):
        """创建网站结构数据"""
        print("正在分析网站结构...")
        
        # 分析HTML文件层次结构
        structure = {}
        categories = {}
        
        for html_file in self.html_files:
            # 确保标题已经提取
            if html_file not in self.page_titles:
                # 如果标题还没有提取，现在提取
                try:
                    full_path = os.path.join(self.output_dir, html_file)
                    if os.path.exists(full_path):
                        with open(full_path, 'r', encoding='utf-8') as f:
                            content = f.read()
                        soup = BeautifulSoup(content, 'html.parser')
                        title = self.extract_page_title(soup, html_file)
                        self.page_titles[html_file] = title
                except:
                    title = os.path.basename(html_file)
                    self.page_titles[html_file] = title
            
            title = self.page_titles.get(html_file, os.path.basename(html_file))
            content = self.page_contents.get(html_file, '')
            
            # 提取标题层级
            headings = self.extract_headings(content)
            
            # 根据文件路径分类
            category = self.get_file_category(html_file)
            if category not in categories:
                categories[category] = []
            
            file_info = {
                'title': title,
                'headings': headings,
                'content_preview': content[:200] + '...' if len(content) > 200 else content,
                'file': html_file
            }
            
            structure[html_file] = file_info
            categories[category].append(file_info)
        
        # 对每个分类中的文件进行排序
        for category in categories:
            categories[category].sort(key=lambda x: x['file'])
        
        self.site_structure = structure
        self.categories = categories
        return structure
    
    def get_file_category(self, html_file):
        """根据文件路径获取分类"""
        # 获取文件所在的目录名作为分类
        dir_name = os.path.dirname(html_file)
        if not dir_name:
            return "根目录"
        
        # 取第一个目录名作为分类
        first_dir = dir_name.split('/')[0]
        return first_dir if first_dir else "根目录"
    
    def extract_headings(self, content):
        """提取内容中的标题"""
        headings = []
        lines = content.split('\n')
        
        for line in lines:
            line = line.strip()
            if line and len(line) < 100:  # 标题通常不会太长
                # 检查是否像标题
                if (line.isupper() or 
                    line.endswith(':') or 
                    line.startswith(('第', 'Chapter', 'Section')) or
                    re.match(r'^\d+\.', line)):
                    headings.append(line)
        
        return headings[:10]  # 最多返回10个标题
    
    def create_index_page(self, output_dir):
        """创建主索引页面"""
        print("正在创建主索引页面...")
        
        index_content = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{os.path.basename(self.chm_file)} - 在线文档</title>
    <link rel="stylesheet" href="assets/css/site.css">
    <link rel="stylesheet" href="assets/css/index.css">
</head>
<body>
    <header class="site-header">
        <div class="container">
            <h1 class="site-title">{os.path.basename(self.chm_file)}</h1>
            <p class="site-subtitle">在线文档浏览</p>
        </div>
    </header>
    
    <nav class="main-nav">
        <div class="container">
            <ul class="nav-list">
                <li><a href="#overview">概览</a></li>
                <li><a href="#contents">目录</a></li>
                <li><a href="#search">搜索</a></li>
            </ul>
        </div>
    </nav>
    
    <main class="main-content">
        <div class="container">
            <section id="overview" class="overview-section">
                <h2>文档概览</h2>
                <div class="stats-grid">
                    <div class="stat-item">
                        <span class="stat-number">{len(self.html_files)}</span>
                        <span class="stat-label">页面</span>
                    </div>
                    <div class="stat-item">
                        <span class="stat-number">{len(self.image_files)}</span>
                        <span class="stat-label">图片</span>
                    </div>
                    <div class="stat-item">
                        <span class="stat-number">{len(self.css_files)}</span>
                        <span class="stat-label">样式文件</span>
                    </div>
                    <div class="stat-item">
                        <span class="stat-number">{len(self.js_files)}</span>
                        <span class="stat-label">脚本文件</span>
                    </div>
                </div>
            </section>
            
            <section id="contents" class="contents-section">
                <h2>文档目录</h2>
                <div class="contents-grid">
                    {self.generate_contents_html()}
                </div>
            </section>
            
            <section id="search" class="search-section">
                <h2>搜索文档</h2>
                <div class="search-box">
                    <input type="text" id="searchInput" placeholder="输入关键词搜索...">
                    <button onclick="searchContent()">搜索</button>
                </div>
                <div id="searchResults" class="search-results"></div>
            </section>
        </div>
    </main>
    
    <footer class="site-footer">
        <div class="container">
            <p>由 CHM转网站工具 生成 | {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
        </div>
    </footer>
    
    <script src="assets/js/site.js"></script>
    <script src="assets/js/search.js"></script>
</body>
</html>"""
        
        # 保存索引页面
        index_path = os.path.join(output_dir, 'index.html')
        with open(index_path, 'w', encoding='utf-8') as f:
            f.write(index_content)
        
        print(f"✅ 主索引页面创建完成: {index_path}")
    
    def generate_contents_html(self):
        """生成分类目录HTML"""
        html = ""
        
        # 按分类组织内容
        for category, files in self.categories.items():
            html += f"""
            <div class="category-section">
                <h3 class="category-title">{category}</h3>
                <div class="category-items">
            """
            
            for file_info in files:
                title = file_info['title']
                headings = file_info['headings']
                preview = file_info['content_preview']
                file_path = file_info['file']
                
                html += f"""
                <div class="content-item">
                    <h4><a href="{file_path}">{title}</a></h4>
                    <div class="content-preview">{preview}</div>
                    {f'<div class="content-headings">{" | ".join(headings[:3])}</div>' if headings else ''}
                </div>
                """
            
            html += """
                </div>
            </div>
            """
        
        return html
    
    def create_site_css(self, output_dir):
        """创建网站样式文件"""
        print("正在创建网站样式...")
        
        css_content = """
/* 网站主样式 */
* {
    margin: 0;
    padding: 0;
    box-sizing: border-box;
}

body {
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
    line-height: 1.6;
    color: #333;
    background-color: #f8f9fa;
}

.container {
    max-width: 1200px;
    margin: 0 auto;
    padding: 0 20px;
}

/* 头部样式 */
.site-header {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    padding: 2rem 0;
    text-align: center;
}

.site-title {
    font-size: 2.5rem;
    margin-bottom: 0.5rem;
    font-weight: 300;
}

.site-subtitle {
    font-size: 1.2rem;
    opacity: 0.9;
}

/* 导航样式 */
.main-nav {
    background: white;
    box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    position: sticky;
    top: 0;
    z-index: 100;
}

.nav-list {
    list-style: none;
    display: flex;
    justify-content: center;
    padding: 1rem 0;
}

.nav-list li {
    margin: 0 1rem;
}

.nav-list a {
    text-decoration: none;
    color: #333;
    font-weight: 500;
    padding: 0.5rem 1rem;
    border-radius: 4px;
    transition: background-color 0.3s;
}

.nav-list a:hover {
    background-color: #f8f9fa;
}

/* 主内容样式 */
.main-content {
    padding: 2rem 0;
}

section {
    margin-bottom: 3rem;
}

h2 {
    font-size: 2rem;
    margin-bottom: 1.5rem;
    color: #2c3e50;
    border-bottom: 2px solid #3498db;
    padding-bottom: 0.5rem;
}

/* 概览统计 */
.stats-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
    gap: 1rem;
    margin-bottom: 2rem;
}

.stat-item {
    background: white;
    padding: 1.5rem;
    border-radius: 8px;
    text-align: center;
    box-shadow: 0 2px 4px rgba(0,0,0,0.1);
}

.stat-number {
    display: block;
    font-size: 2rem;
    font-weight: bold;
    color: #3498db;
}

.stat-label {
    color: #666;
    font-size: 0.9rem;
}

/* 目录样式 */
.contents-grid {
    display: flex;
    flex-direction: column;
    gap: 2rem;
}

.category-section {
    background: white;
    border-radius: 8px;
    box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    overflow: hidden;
}

.category-title {
    background: #3498db;
    color: white;
    margin: 0;
    padding: 1rem;
    font-size: 1.3rem;
    font-weight: 500;
}

.category-items {
    padding: 1rem;
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
    gap: 1rem;
}

.content-item {
    background: white;
    padding: 1.5rem;
    border-radius: 8px;
    box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    transition: transform 0.3s, box-shadow 0.3s;
}

.content-item:hover {
    transform: translateY(-2px);
    box-shadow: 0 4px 8px rgba(0,0,0,0.15);
}

.content-item h3 {
    margin-bottom: 1rem;
}

.content-item h3 a {
    text-decoration: none;
    color: #2c3e50;
    font-size: 1.2rem;
}

.content-item h3 a:hover {
    color: #3498db;
}

.content-preview {
    color: #666;
    font-size: 0.9rem;
    margin-bottom: 1rem;
    line-height: 1.5;
}

.content-headings {
    font-size: 0.8rem;
    color: #999;
    font-style: italic;
}

/* 搜索样式 */
.search-box {
    display: flex;
    max-width: 500px;
    margin: 0 auto 2rem;
}

.search-box input {
    flex: 1;
    padding: 0.75rem;
    border: 2px solid #ddd;
    border-radius: 4px 0 0 4px;
    font-size: 1rem;
}

.search-box button {
    padding: 0.75rem 1.5rem;
    background: #3498db;
    color: white;
    border: none;
    border-radius: 0 4px 4px 0;
    cursor: pointer;
    font-size: 1rem;
}

.search-box button:hover {
    background: #2980b9;
}

.search-results {
    background: white;
    border-radius: 8px;
    box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    padding: 1rem;
    min-height: 100px;
}

/* 页脚样式 */
.site-footer {
    background: #2c3e50;
    color: white;
    text-align: center;
    padding: 2rem 0;
    margin-top: 3rem;
}

        /* 页面导航样式 */
        .site-nav {
            background: #34495e;
            padding: 0.5rem 0;
            margin-bottom: 1rem;
        }

        .nav-container {
            max-width: 1200px;
            margin: 0 auto;
            padding: 0 20px;
            display: flex;
            gap: 1rem;
        }

        .site-nav a {
            color: white;
            text-decoration: none;
            padding: 0.5rem 1rem;
            border-radius: 4px;
            transition: background-color 0.3s;
        }

        .site-nav a:hover {
            background-color: #2c3e50;
        }

        /* 多列布局支持 */
        .WordSection1 {
            column-count: 3;
            column-gap: 20px;
            column-rule: 1px solid #ddd;
            break-inside: avoid;
        }

        /* 响应式多列布局 */
        @media (max-width: 1200px) {
            .WordSection1 {
                column-count: 2;
            }
        }

        @media (max-width: 768px) {
            .WordSection1 {
                column-count: 1;
            }
        }

        /* 确保内容在多列中正确显示 */
        .WordSection1 h1,
        .WordSection1 h2,
        .WordSection1 h3,
        .WordSection1 h4,
        .WordSection1 h5,
        .WordSection1 h6 {
            break-after: avoid;
            break-inside: avoid;
        }

        .WordSection1 p,
        .WordSection1 div {
            break-inside: avoid;
        }

        .WordSection1 table {
            break-inside: avoid;
        }

/* 页面内容样式 */
.page-content {
    max-width: 1200px;
    margin: 0 auto;
    padding: 0 20px;
}

.page-content img {
    max-width: 100%;
    height: auto;
    display: block;
    margin: 1rem auto;
}

.page-content table {
    width: 100%;
    border-collapse: collapse;
    margin: 1rem 0;
}

.page-content th,
.page-content td {
    border: 1px solid #ddd;
    padding: 0.5rem;
    text-align: left;
}

.page-content th {
    background-color: #f8f9fa;
}

/* 响应式设计 */
@media (max-width: 768px) {
    .site-title {
        font-size: 2rem;
    }
    
    .nav-list {
        flex-direction: column;
        align-items: center;
    }
    
    .nav-list li {
        margin: 0.25rem 0;
    }
    
    .contents-grid {
        grid-template-columns: 1fr;
    }
    
    .stats-grid {
        grid-template-columns: repeat(2, 1fr);
    }
    
    .nav-container {
        flex-direction: column;
        gap: 0.5rem;
    }
}
"""
        
        css_dir = os.path.join(output_dir, 'assets', 'css')
        os.makedirs(css_dir, exist_ok=True)
        
        css_path = os.path.join(css_dir, 'site.css')
        with open(css_path, 'w', encoding='utf-8') as f:
            f.write(css_content)
        
        print(f"✅ 网站样式创建完成: {css_path}")
    
    def create_site_js(self, output_dir):
        """创建网站JavaScript文件"""
        print("正在创建网站脚本...")
        
        # 主脚本
        main_js = """
// 网站主脚本
document.addEventListener('DOMContentLoaded', function() {
    // 平滑滚动
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function (e) {
            e.preventDefault();
            const target = document.querySelector(this.getAttribute('href'));
            if (target) {
                target.scrollIntoView({
                    behavior: 'smooth',
                    block: 'start'
                });
            }
        });
    });
    
    // 导航高亮
    const sections = document.querySelectorAll('section[id]');
    const navLinks = document.querySelectorAll('.nav-list a[href^="#"]');
    
    window.addEventListener('scroll', function() {
        let current = '';
        sections.forEach(section => {
            const sectionTop = section.offsetTop;
            const sectionHeight = section.clientHeight;
            if (scrollY >= (sectionTop - 200)) {
                current = section.getAttribute('id');
            }
        });
        
        navLinks.forEach(link => {
            link.classList.remove('active');
            if (link.getAttribute('href') === '#' + current) {
                link.classList.add('active');
            }
        });
    });
});
"""
        
        # 搜索脚本
        search_js = """
// 搜索功能
const siteData = """ + json.dumps(self.site_structure, ensure_ascii=False, indent=2) + """;

function searchContent() {
    const searchTerm = document.getElementById('searchInput').value.toLowerCase();
    const resultsContainer = document.getElementById('searchResults');
    
    if (!searchTerm.trim()) {
        resultsContainer.innerHTML = '<p>请输入搜索关键词</p>';
        return;
    }
    
    const results = [];
    
    // 搜索页面标题和内容
    for (const [file, data] of Object.entries(siteData)) {
        const title = data.title.toLowerCase();
        const content = data.content_preview.toLowerCase();
        const headings = data.headings.join(' ').toLowerCase();
        
        if (title.includes(searchTerm) || content.includes(searchTerm) || headings.includes(searchTerm)) {
            results.push({
                file: file,
                title: data.title,
                preview: data.content_preview,
                headings: data.headings
            });
        }
    }
    
    // 显示搜索结果
    if (results.length === 0) {
        resultsContainer.innerHTML = '<p>没有找到相关结果</p>';
        return;
    }
    
    let html = '<h3>搜索结果 (' + results.length + ' 个结果)</h3>';
    results.forEach(result => {
        html += `
            <div class="search-result-item">
                <h4><a href="${result.file}">${result.title}</a></h4>
                <p class="search-preview">${result.preview}</p>
                ${result.headings.length > 0 ? '<p class="search-headings">相关标题: ' + result.headings.slice(0, 3).join(', ') + '</p>' : ''}
            </div>
        `;
    });
    
    resultsContainer.innerHTML = html;
}

// 搜索框回车事件
document.getElementById('searchInput').addEventListener('keypress', function(e) {
    if (e.key === 'Enter') {
        searchContent();
    }
});
"""
        
        js_dir = os.path.join(output_dir, 'assets', 'js')
        os.makedirs(js_dir, exist_ok=True)
        
        # 保存主脚本
        main_js_path = os.path.join(js_dir, 'site.js')
        with open(main_js_path, 'w', encoding='utf-8') as f:
            f.write(main_js)
        
        # 保存搜索脚本
        search_js_path = os.path.join(js_dir, 'search.js')
        with open(search_js_path, 'w', encoding='utf-8') as f:
            f.write(search_js)
        
        print(f"✅ 网站脚本创建完成")
    
    def convert(self, chm_path, output_dir=None):
        """执行CHM到网站的转换"""
        try:
            print("🚀 开始CHM转网站转换...")
            print("=" * 60)
            
            # 设置文件路径
            self.chm_file = chm_path
            
            if output_dir is None:
                base_name = os.path.splitext(os.path.basename(chm_path))[0]
                output_dir = f"{base_name}_website"
            
            self.output_dir = output_dir
            
            # 检查输入文件
            if not os.path.exists(chm_path):
                print(f"❌ 输入文件不存在: {chm_path}")
                return False
            
            # 创建输出目录
            os.makedirs(output_dir, exist_ok=True)
            
            # 创建临时提取目录
            with tempfile.TemporaryDirectory() as temp_dir:
                print(f"📁 临时提取目录: {temp_dir}")
                
                # 提取CHM文件
                if not self.extract_chm_with_7zip(chm_path, temp_dir):
                    return False
                
                # 扫描提取的文件
                self.scan_extracted_files(temp_dir)
                
                # 处理HTML文件
                print("正在处理HTML文件...")
                processed_count = 0
                for html_file in self.html_files:
                    if self.process_html_file(html_file, temp_dir, output_dir):
                        processed_count += 1
                
                print(f"✅ 处理完成 {processed_count}/{len(self.html_files)} 个HTML文件")
                
                # 创建网站结构数据（在处理完HTML文件后）
                self.create_site_structure()
                
                # 复制资源文件
                self.copy_assets(temp_dir, output_dir)
                
                # 创建网站文件
                self.create_site_css(output_dir)
                self.create_site_js(output_dir)
                self.create_index_page(output_dir)
            
            print("=" * 60)
            print("🎉 CHM转网站转换完成!")
            print(f"📁 输出目录: {output_dir}")
            print(f"🌐 打开 {output_dir}/index.html 在浏览器中查看")
            print("=" * 60)
            
            return True
            
        except Exception as e:
            print(f"❌ 转换失败: {e}")
            return False


def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description='CHM文件转换为完整网站')
    parser.add_argument('input_file', help='输入的CHM文件路径')
    parser.add_argument('-o', '--output', help='输出的网站目录路径（可选）')
    parser.add_argument('-v', '--verbose', action='store_true', help='显示详细信息')
    
    args = parser.parse_args()
    
    # 创建转换器
    converter = CHMToWebsiteConverter()
    
    # 执行转换
    success = converter.convert(args.input_file, args.output)
    
    if success:
        print("转换成功完成!")
        sys.exit(0)
    else:
        print("转换失败!")
        sys.exit(1)


if __name__ == "__main__":
    main()
