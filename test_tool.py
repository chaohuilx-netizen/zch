#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CHM转TXT工具测试脚本
"""

import os
import sys
from chm_to_txt import CHMToTXTConverter


def test_converter():
    """测试转换器功能"""
    print("=" * 50)
    print("CHM转TXT工具测试")
    print("=" * 50)
    
    # 创建转换器实例
    converter = CHMToTXTConverter()
    
    # 检查7zip是否可用
    try:
        import subprocess
        result = subprocess.run(['7z'], capture_output=True, text=True)
        print("✅ 7zip工具可用")
    except FileNotFoundError:
        print("❌ 7zip工具不可用，请安装p7zip")
        return False
    
    # 检查依赖库
    try:
        import chardet
        import bs4
        import lxml
        print("✅ 所有依赖库已安装")
    except ImportError as e:
        print(f"❌ 缺少依赖库: {e}")
        return False
    
    print("✅ 工具准备就绪")
    print("\n使用方法:")
    print("1. 命令行: python3 chm_to_txt.py <chm文件>")
    print("2. 图形界面: python3 chm_to_txt_gui.py")
    print("3. 自动安装: python3 install.py")
    
    return True


if __name__ == '__main__':
    success = test_converter()
    if not success:
        sys.exit(1)

