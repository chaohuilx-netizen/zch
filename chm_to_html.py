#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CHM文件导出为HTML工具
支持将CHM（Compiled HTML Help）文件转换为HTML格式，保留原始样式和结构
"""

import os
import sys
import argparse
import chardet
import subprocess
import tempfile
import shutil
from pathlib import Path
from bs4 import BeautifulSoup
import re


class CHMToHTMLConverter:
    """CHM文件转HTML转换器"""
    
    def __init__(self):
        self.chm_file = None
        self.output_dir = None
        self.extracted_files = {}
        self.html_files = []
        self.css_files = []
        self.js_files = []
        self.image_files = []
        
    def detect_encoding(self, data):
        """检测文本编码"""
        try:
            result = chardet.detect(data)
            return result['encoding'] if result['confidence'] > 0.7 else 'utf-8'
        except:
            return 'utf-8'
    
    def extract_chm_with_7zip(self, chm_path, extract_dir):
        """使用7zip提取CHM文件"""
        try:
            cmd = ['7z', 'x', chm_path, f'-o{extract_dir}', '-y']
            result = subprocess.run(cmd, capture_output=True, text=True, check=True)
            
            if result.returncode != 0:
                raise Exception(f"7zip提取失败: {result.stderr}")
            
            print(f"CHM文件已提取到: {extract_dir}")
            return True
            
        except subprocess.CalledProcessError as e:
            raise Exception(f"7zip命令执行失败: {e}")
        except FileNotFoundError:
            raise Exception("未找到7zip工具，请确保已安装p7zip")
    
    def scan_extracted_files(self, temp_dir):
        """扫描提取的文件并分类"""
        print("正在扫描提取的文件...")
        
        for root, dirs, files in os.walk(temp_dir):
            for file in files:
                file_path = os.path.join(root, file)
                rel_path = os.path.relpath(file_path, temp_dir)
                
                # 按文件类型分类
                if file.lower().endswith(('.html', '.htm')):
                    self.html_files.append((file_path, rel_path))
                elif file.lower().endswith(('.css')):
                    self.css_files.append((file_path, rel_path))
                elif file.lower().endswith(('.js')):
                    self.js_files.append((file_path, rel_path))
                elif file.lower().endswith(('.jpg', '.jpeg', '.png', '.gif', '.bmp', '.ico', '.svg')):
                    self.image_files.append((file_path, rel_path))
        
        print(f"找到文件:")
        print(f"  HTML文件: {len(self.html_files)}")
        print(f"  CSS文件: {len(self.css_files)}")
        print(f"  JavaScript文件: {len(self.js_files)}")
        print(f"  图片文件: {len(self.image_files)}")
    
    def copy_resources(self, temp_dir, output_dir):
        """复制资源文件到输出目录"""
        print("正在复制资源文件...")
        
        # 创建资源目录
        css_dir = os.path.join(output_dir, 'css')
        js_dir = os.path.join(output_dir, 'js')
        images_dir = os.path.join(output_dir, 'images')
        
        os.makedirs(css_dir, exist_ok=True)
        os.makedirs(js_dir, exist_ok=True)
        os.makedirs(images_dir, exist_ok=True)
        
        # 复制CSS文件
        for file_path, rel_path in self.css_files:
            dest_path = os.path.join(css_dir, os.path.basename(file_path))
            shutil.copy2(file_path, dest_path)
            print(f"  复制CSS: {os.path.basename(file_path)}")
        
        # 复制JavaScript文件
        for file_path, rel_path in self.js_files:
            dest_path = os.path.join(js_dir, os.path.basename(file_path))
            shutil.copy2(file_path, dest_path)
            print(f"  复制JS: {os.path.basename(file_path)}")
        
        # 复制图片文件
        for file_path, rel_path in self.image_files:
            dest_path = os.path.join(images_dir, os.path.basename(file_path))
            shutil.copy2(file_path, dest_path)
            print(f"  复制图片: {os.path.basename(file_path)}")
    
    def process_html_file(self, file_path, rel_path, output_dir):
        """处理单个HTML文件"""
        try:
            # 读取HTML文件
            with open(file_path, 'rb') as f:
                data = f.read()
            
            # 检测编码
            encoding = self.detect_encoding(data)
            html_content = data.decode(encoding, errors='ignore')
            
            # 解析HTML
            soup = BeautifulSoup(html_content, 'html.parser')
            
            # 修复相对路径链接
            self.fix_relative_paths(soup, rel_path)
            
            # 添加导航和样式
            self.add_navigation_and_styles(soup)
            
            # 生成输出文件名
            output_filename = self.generate_output_filename(rel_path)
            output_path = os.path.join(output_dir, output_filename)
            
            # 确保输出目录存在
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            
            # 写入处理后的HTML
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(str(soup))
            
            return output_filename
            
        except Exception as e:
            print(f"处理HTML文件 {rel_path} 时出错: {e}")
            return None
    
    def fix_relative_paths(self, soup, current_path):
        """修复HTML中的相对路径"""
        # 修复CSS链接
        for link in soup.find_all('link', rel='stylesheet'):
            if link.get('href'):
                link['href'] = self.fix_path(link['href'], current_path)
        
        # 修复JavaScript引用
        for script in soup.find_all('script', src=True):
            script['src'] = self.fix_path(script['src'], current_path)
        
        # 修复图片链接
        for img in soup.find_all('img', src=True):
            img['src'] = self.fix_path(img['src'], current_path)
        
        # 修复其他链接
        for a in soup.find_all('a', href=True):
            href = a['href']
            if not href.startswith(('http://', 'https://', 'mailto:', '#')):
                a['href'] = self.fix_path(href, current_path)
    
    def fix_path(self, path, current_path):
        """修复单个路径"""
        if path.startswith(('http://', 'https://', 'mailto:', '#')):
            return path
        
        # 如果是相对路径，转换为相对于根目录的路径
        if not path.startswith('/'):
            # 计算相对路径
            current_dir = os.path.dirname(current_path)
            if current_dir:
                return f"../{current_dir}/{path}"
            else:
                return path
        return path
    
    def add_navigation_and_styles(self, soup):
        """添加导航和样式"""
        # 添加自定义CSS
        custom_css = """
        <style>
        body { font-family: Arial, sans-serif; margin: 20px; }
        .chm-nav { background: #f0f0f0; padding: 10px; margin-bottom: 20px; border-radius: 5px; }
        .chm-nav a { margin-right: 15px; text-decoration: none; color: #0066cc; }
        .chm-nav a:hover { text-decoration: underline; }
        .chm-content { max-width: 1200px; margin: 0 auto; }
        .chm-header { border-bottom: 2px solid #ccc; padding-bottom: 10px; margin-bottom: 20px; }
        </style>
        """
        
        # 在head中添加样式
        head = soup.find('head')
        if head:
            head.append(BeautifulSoup(custom_css, 'html.parser'))
        
        # 添加导航栏
        nav_html = """
        <div class="chm-nav">
            <a href="../index.html">首页</a>
            <a href="javascript:history.back()">返回</a>
            <a href="javascript:window.print()">打印</a>
        </div>
        """
        
        # 在body开始处添加导航
        body = soup.find('body')
        if body:
            body.insert(0, BeautifulSoup(nav_html, 'html.parser'))
    
    def generate_output_filename(self, rel_path):
        """生成输出文件名"""
        # 清理文件名，替换特殊字符
        filename = rel_path.replace('/', '_').replace('\\', '_')
        filename = re.sub(r'[<>:"|?*]', '_', filename)
        
        # 确保以.html结尾
        if not filename.lower().endswith(('.html', '.htm')):
            filename += '.html'
        
        return filename
    
    def create_index_html(self, output_dir, processed_files):
        """创建索引页面"""
        print("正在创建索引页面...")
        
        # 确保有处理过的文件
        if not processed_files:
            print("警告: 没有处理过的文件，跳过索引页面创建")
            return
        
        index_content = f"""
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>CHM文件内容索引</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 20px; background-color: #f5f5f5; }}
        .container {{ max-width: 1200px; margin: 0 auto; background: white; padding: 20px; border-radius: 10px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }}
        h1 {{ color: #333; text-align: center; border-bottom: 3px solid #0066cc; padding-bottom: 10px; }}
        .file-list {{ margin-top: 20px; }}
        .file-item {{ padding: 10px; border-bottom: 1px solid #eee; }}
        .file-item:hover {{ background-color: #f9f9f9; }}
        .file-item a {{ text-decoration: none; color: #0066cc; font-weight: bold; }}
        .file-item a:hover {{ text-decoration: underline; }}
        .file-path {{ color: #666; font-size: 0.9em; margin-left: 20px; }}
        .stats {{ background: #e8f4fd; padding: 15px; border-radius: 5px; margin-bottom: 20px; }}
        .stats h3 {{ margin-top: 0; color: #0066cc; }}
    </style>
</head>
<body>
    <div class="container">
        <h1>CHM文件内容索引</h1>
        
        <div class="stats">
            <h3>转换统计</h3>
            <p><strong>源文件:</strong> {os.path.basename(self.chm_file) if self.chm_file else '未知'}</p>
            <p><strong>转换时间:</strong> {__import__('datetime').datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
            <p><strong>HTML文件数:</strong> {len(processed_files)}</p>
            <p><strong>CSS文件数:</strong> {len(self.css_files)}</p>
            <p><strong>JavaScript文件数:</strong> {len(self.js_files)}</p>
            <p><strong>图片文件数:</strong> {len(self.image_files)}</p>
        </div>
        
        <div class="file-list">
            <h3>文件列表</h3>
"""
        
        # 添加文件列表
        for i, (original_path, output_file) in enumerate(processed_files, 1):
            display_name = os.path.basename(original_path)
            if not display_name:
                display_name = f"文件_{i}"
            
            index_content += f"""
            <div class="file-item">
                <a href="{output_file}" target="_blank">{display_name}</a>
                <div class="file-path">{original_path}</div>
            </div>
"""
        
        index_content += """
        </div>
    </div>
</body>
</html>
"""
        
        # 写入索引文件
        index_path = os.path.join(output_dir, 'index.html')
        with open(index_path, 'w', encoding='utf-8') as f:
            f.write(index_content)
        
        print(f"索引页面已创建: {index_path}")
    
    def convert(self, chm_path, output_path=None):
        """转换CHM文件为HTML"""
        try:
            # 检查输入文件
            if not os.path.exists(chm_path):
                raise FileNotFoundError(f"CHM文件不存在: {chm_path}")
            
            if not chm_path.lower().endswith('.chm'):
                raise ValueError("输入文件必须是CHM格式")
            
            # 设置输出目录
            if output_path is None:
                output_path = os.path.splitext(chm_path)[0] + '_html'
            
            # 创建输出目录
            os.makedirs(output_path, exist_ok=True)
            
            print(f"开始转换: {chm_path} -> {output_path}")
            
            # 创建临时目录并提取CHM文件
            with tempfile.TemporaryDirectory() as temp_dir:
                self.extract_chm_with_7zip(chm_path, temp_dir)
                
                # 扫描提取的文件
                self.scan_extracted_files(temp_dir)
                
                if not self.html_files:
                    print("警告: 没有找到HTML文件")
                    return False
                
                # 复制资源文件
                self.copy_resources(temp_dir, output_path)
                
                # 处理HTML文件
                processed_files = []
                for i, (file_path, rel_path) in enumerate(self.html_files, 1):
                    print(f"处理HTML文件 {i}/{len(self.html_files)}: {rel_path}")
                    output_file = self.process_html_file(file_path, rel_path, output_path)
                    if output_file:
                        processed_files.append((rel_path, output_file))
                
                # 创建索引页面
                self.create_index_html(output_path, processed_files)
            
            print(f"转换完成! 输出目录: {output_path}")
            print(f"处理文件数: {len(processed_files)}")
            print(f"请打开 {os.path.join(output_path, 'index.html')} 查看结果")
            
            return True
            
        except Exception as e:
            print(f"转换失败: {e}")
            return False


def main():
    """主函数"""
    parser = argparse.ArgumentParser(
        description='CHM文件导出为HTML工具',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
使用示例:
  python chm_to_html.py input.chm
  python chm_to_html.py input.chm -o output_html
  python chm_to_html.py input.chm --output output_html
        """
    )
    
    parser.add_argument('input_file', help='输入的CHM文件路径')
    parser.add_argument('-o', '--output', help='输出的HTML目录路径（可选）')
    parser.add_argument('-v', '--verbose', action='store_true', help='显示详细信息')
    
    args = parser.parse_args()
    
    # 创建转换器
    converter = CHMToHTMLConverter()
    
    # 执行转换
    success = converter.convert(args.input_file, args.output)
    
    if success:
        print("转换成功完成!")
        sys.exit(0)
    else:
        print("转换失败!")
        sys.exit(1)


if __name__ == '__main__':
    main()
