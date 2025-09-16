#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CHM转换工具使用示例
展示如何使用TXT和HTML转换功能
"""

import os
import sys
from chm_to_txt import CHMToTXTConverter
from chm_to_html import CHMToHTMLConverter

def example_txt_conversion():
    """TXT转换示例"""
    print("=" * 60)
    print("📄 TXT转换示例")
    print("=" * 60)
    
    # 示例CHM文件路径
    chm_file = "20200930-H3C S5000PV5-EI系列以太网交换机 配置指导-R1115-6W100.chm"
    
    if not os.path.exists(chm_file):
        print(f"❌ 示例文件不存在: {chm_file}")
        return False
    
    # 创建TXT转换器
    converter = CHMToTXTConverter()
    
    # 执行转换
    output_file = "示例输出.txt"
    print(f"🔄 开始转换: {chm_file} -> {output_file}")
    
    success = converter.convert(chm_file, output_file)
    
    if success:
        print(f"✅ TXT转换成功! 输出文件: {output_file}")
        return True
    else:
        print("❌ TXT转换失败!")
        return False

def example_html_conversion():
    """HTML转换示例"""
    print("\n" + "=" * 60)
    print("🌐 HTML转换示例")
    print("=" * 60)
    
    # 示例CHM文件路径
    chm_file = "20200930-H3C S5000PV5-EI系列以太网交换机 配置指导-R1115-6W100.chm"
    
    if not os.path.exists(chm_file):
        print(f"❌ 示例文件不存在: {chm_file}")
        return False
    
    # 创建HTML转换器
    converter = CHMToHTMLConverter()
    
    # 执行转换
    output_dir = "示例输出_html"
    print(f"🔄 开始转换: {chm_file} -> {output_dir}")
    
    success = converter.convert(chm_file, output_dir)
    
    if success:
        print(f"✅ HTML转换成功! 输出目录: {output_dir}")
        print(f"📁 打开 {output_dir}/index.html 在浏览器中查看")
        return True
    else:
        print("❌ HTML转换失败!")
        return False

def main():
    """主函数"""
    print("🔧 CHM转换工具使用示例")
    print("=" * 60)
    
    # 检查示例文件
    chm_file = "20200930-H3C S5000PV5-EI系列以太网交换机 配置指导-R1115-6W100.chm"
    if not os.path.exists(chm_file):
        print(f"❌ 示例文件不存在: {chm_file}")
        print("请确保示例CHM文件在当前目录中")
        return
    
    print(f"📁 使用示例文件: {chm_file}")
    
    # 选择转换类型
    print("\n请选择转换类型:")
    print("1. TXT转换")
    print("2. HTML转换")
    print("3. 两种格式都转换")
    
    choice = input("\n请输入选择 (1-3): ").strip()
    
    if choice == '1':
        example_txt_conversion()
    elif choice == '2':
        example_html_conversion()
    elif choice == '3':
        example_txt_conversion()
        example_html_conversion()
    else:
        print("❌ 无效选择")

if __name__ == "__main__":
    main()