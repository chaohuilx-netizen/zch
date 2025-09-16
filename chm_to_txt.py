#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CHM文件导出为TXT工具
支持将CHM（Compiled HTML Help）文件转换为纯文本格式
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


class CHMToTXTConverter:
    """CHM文件转TXT转换器"""
    
    def __init__(self):
        self.chm_file = None
        self.output_file = None
        
    def detect_encoding(self, data):
        """检测文本编码"""
        try:
            result = chardet.detect(data)
            return result['encoding'] if result['confidence'] > 0.7 else 'utf-8'
        except:
            return 'utf-8'
    
    def html_to_text(self, html_content):
        """将HTML内容转换为纯文本"""
        try:
            soup = BeautifulSoup(html_content, 'html.parser')
            
            # 移除脚本和样式标签
            for script in soup(["script", "style"]):
                script.decompose()
            
            # 获取纯文本
            text = soup.get_text()
            
            # 清理多余的空白字符
            lines = (line.strip() for line in text.splitlines())
            chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
            text = '\n'.join(chunk for chunk in chunks if chunk)
            
            return text
        except Exception as e:
            print(f"HTML解析错误: {e}")
            return html_content
    
    def extract_chm_with_7zip(self, chm_path, extract_dir):
        """使用7zip提取CHM文件"""
        try:
            # 使用7zip提取CHM文件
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
    
    def extract_chm_content(self, chm_path):
        """提取CHM文件内容"""
        try:
            # 创建临时目录
            with tempfile.TemporaryDirectory() as temp_dir:
                print(f"正在解析CHM文件: {chm_path}")
                
                # 使用7zip提取CHM文件
                self.extract_chm_with_7zip(chm_path, temp_dir)
                
                # 扫描提取的文件
                content_parts = []
                html_files = []
                text_files = []
                
                # 递归扫描所有文件
                for root, dirs, files in os.walk(temp_dir):
                    for file in files:
                        file_path = os.path.join(root, file)
                        rel_path = os.path.relpath(file_path, temp_dir)
                        
                        if file.lower().endswith(('.html', '.htm')):
                            html_files.append((file_path, rel_path))
                        elif file.lower().endswith(('.txt', '.text')):
                            text_files.append((file_path, rel_path))
                
                print(f"找到HTML文件: {len(html_files)}")
                print(f"找到文本文件: {len(text_files)}")
                
                # 处理HTML文件
                for i, (file_path, rel_path) in enumerate(html_files, 1):
                    try:
                        print(f"处理HTML文件 {i}/{len(html_files)}: {rel_path}")
                        
                        with open(file_path, 'rb') as f:
                            data = f.read()
                        
                        # 检测编码
                        encoding = self.detect_encoding(data)
                        html_content = data.decode(encoding, errors='ignore')
                        
                        # 转换为纯文本
                        text_content = self.html_to_text(html_content)
                        
                        if text_content.strip():
                            content_parts.append(f"=== {rel_path} ===\n{text_content}\n")
                            
                    except Exception as e:
                        print(f"处理文件 {rel_path} 时出错: {e}")
                        continue
                
                # 处理文本文件
                for i, (file_path, rel_path) in enumerate(text_files, 1):
                    try:
                        print(f"处理文本文件 {i}/{len(text_files)}: {rel_path}")
                        
                        with open(file_path, 'rb') as f:
                            data = f.read()
                        
                        # 检测编码
                        encoding = self.detect_encoding(data)
                        text_content = data.decode(encoding, errors='ignore')
                        
                        if text_content.strip():
                            content_parts.append(f"=== {rel_path} ===\n{text_content}\n")
                            
                    except Exception as e:
                        print(f"处理文件 {rel_path} 时出错: {e}")
                        continue
                
                return '\n'.join(content_parts)
            
        except Exception as e:
            raise Exception(f"CHM文件解析失败: {e}")
    
    def convert(self, chm_path, output_path=None):
        """转换CHM文件为TXT"""
        try:
            # 检查输入文件
            if not os.path.exists(chm_path):
                raise FileNotFoundError(f"CHM文件不存在: {chm_path}")
            
            if not chm_path.lower().endswith('.chm'):
                raise ValueError("输入文件必须是CHM格式")
            
            # 设置输出文件路径
            if output_path is None:
                # 获取文件名（不包含扩展名）
                base_name = os.path.splitext(os.path.basename(chm_path))[0]
                # 获取目录路径
                dir_path = os.path.dirname(chm_path)
                # 构建输出路径
                if dir_path:
                    output_path = os.path.join(dir_path, base_name + '.txt')
                else:
                    output_path = base_name + '.txt'
            
            print(f"开始转换: {chm_path} -> {output_path}")
            
            # 提取内容
            content = self.extract_chm_content(chm_path)
            
            if not content.strip():
                print("警告: 没有提取到任何内容")
                return False
            
            # 写入输出文件
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(f"CHM文件转换结果\n")
                f.write(f"源文件: {chm_path}\n")
                f.write(f"转换时间: {__import__('datetime').datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write("=" * 50 + "\n\n")
                f.write(content)
            
            print(f"转换完成! 输出文件: {output_path}")
            print(f"文件大小: {os.path.getsize(output_path)} 字节")
            
            return True
            
        except Exception as e:
            print(f"转换失败: {e}")
            return False


def main():
    """主函数"""
    parser = argparse.ArgumentParser(
        description='CHM文件导出为TXT工具',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
使用示例:
  python chm_to_txt.py input.chm
  python chm_to_txt.py input.chm -o output.txt
  python chm_to_txt.py input.chm --output output.txt
        """
    )
    
    parser.add_argument('input_file', help='输入的CHM文件路径')
    parser.add_argument('-o', '--output', help='输出的TXT文件路径（可选）')
    parser.add_argument('-f', '--format', choices=['txt', 'html'], default='txt', help='输出格式：txt或html（默认：txt）')
    parser.add_argument('-v', '--verbose', action='store_true', help='显示详细信息')
    
    args = parser.parse_args()
    
    # 根据格式选择转换器
    if args.format == 'html':
        from chm_to_html import CHMToHTMLConverter
        converter = CHMToHTMLConverter()
    else:
        converter = CHMToTXTConverter()
    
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
