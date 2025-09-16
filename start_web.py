#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CHM转换工具 - Web界面启动脚本
"""

import os
import sys
import webbrowser
import time
import threading
from chm_web_converter import app

def open_browser():
    """延迟打开浏览器"""
    time.sleep(2)  # 等待服务器启动
    webbrowser.open('http://localhost:8080')

def main():
    print("🚀 CHM转换工具Web界面启动中...")
    print("=" * 50)
    print("📁 上传目录:", os.path.abspath("uploads"))
    print("📁 输出目录:", os.path.abspath("outputs"))
    print("🌐 访问地址: http://localhost:8080")
    print("=" * 50)
    print("💡 提示: 浏览器将自动打开，如果没有请手动访问上述地址")
    print("🛑 按 Ctrl+C 停止服务")
    print("=" * 50)
    
    # 在后台线程中打开浏览器
    browser_thread = threading.Thread(target=open_browser)
    browser_thread.daemon = True
    browser_thread.start()
    
    try:
        # 启动Flask应用
        app.run(debug=True, host='0.0.0.0', port=8080)
    except KeyboardInterrupt:
        print("\n🛑 服务已停止")
        sys.exit(0)

if __name__ == '__main__':
    main()
