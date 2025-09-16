#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CHM转TXT工具安装脚本
"""

import subprocess
import sys
import os


def install_requirements():
    """安装依赖包"""
    print("正在安装依赖包...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("依赖包安装成功!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"依赖包安装失败: {e}")
        return False


def test_dependencies():
    """测试依赖库是否正常工作"""
    print("测试依赖库...")
    try:
        import chardet
        import bs4
        import lxml
        print("依赖库导入成功!")
        return True
    except ImportError as e:
        print(f"依赖库导入失败: {e}")
        return False


def create_desktop_shortcut():
    """创建桌面快捷方式（macOS）"""
    try:
        desktop_path = os.path.expanduser("~/Desktop")
        script_path = os.path.abspath("chm_to_txt_gui.py")
        
        shortcut_content = f"""#!/bin/bash
cd "{os.path.dirname(script_path)}"
python3 "{script_path}"
"""
        
        shortcut_path = os.path.join(desktop_path, "CHM转TXT工具.command")
        with open(shortcut_path, 'w') as f:
            f.write(shortcut_content)
        
        # 设置执行权限
        os.chmod(shortcut_path, 0o755)
        print(f"桌面快捷方式已创建: {shortcut_path}")
        return True
    except Exception as e:
        print(f"创建桌面快捷方式失败: {e}")
        return False


def main():
    """主安装流程"""
    print("=" * 50)
    print("CHM转TXT工具安装程序")
    print("=" * 50)
    
    # 检查Python版本
    if sys.version_info < (3, 6):
        print("错误: 需要Python 3.6或更高版本")
        return False
    
    print(f"Python版本: {sys.version}")
    
    # 安装依赖
    if not install_requirements():
        return False
    
    # 测试依赖库
    if not test_dependencies():
        return False
    
    # 创建快捷方式
    create_desktop_shortcut()
    
    print("\n" + "=" * 50)
    print("安装完成!")
    print("=" * 50)
    print("使用方法:")
    print("1. 命令行版本: python3 chm_to_txt.py <chm文件>")
    print("2. 图形界面版本: python3 chm_to_txt_gui.py")
    print("3. 双击桌面快捷方式启动图形界面")
    print("=" * 50)
    
    return True


if __name__ == '__main__':
    success = main()
    if not success:
        sys.exit(1)
