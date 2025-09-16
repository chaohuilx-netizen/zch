#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CHM文件导出为TXT工具 - 图形界面版本
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import threading
import os
from pathlib import Path
from chm_to_txt import CHMToTXTConverter


class CHMToTXTGUI:
    """CHM转TXT图形界面"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("CHM文件导出为TXT工具")
        self.root.geometry("600x500")
        
        # 设置样式
        style = ttk.Style()
        style.theme_use('clam')
        
        # 创建主框架
        self.create_widgets()
        
        # 转换器实例
        self.converter = CHMToTXTConverter()
        
    def create_widgets(self):
        """创建界面组件"""
        # 主框架
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # 配置网格权重
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        
        # 输入文件选择
        ttk.Label(main_frame, text="CHM文件:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.input_var = tk.StringVar()
        input_frame = ttk.Frame(main_frame)
        input_frame.grid(row=0, column=1, sticky=(tk.W, tk.E), pady=5)
        input_frame.columnconfigure(0, weight=1)
        
        self.input_entry = ttk.Entry(input_frame, textvariable=self.input_var, width=50)
        self.input_entry.grid(row=0, column=0, sticky=(tk.W, tk.E), padx=(0, 5))
        
        ttk.Button(input_frame, text="浏览", command=self.browse_input_file).grid(row=0, column=1)
        
        # 输出文件选择
        ttk.Label(main_frame, text="输出文件:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.output_var = tk.StringVar()
        output_frame = ttk.Frame(main_frame)
        output_frame.grid(row=1, column=1, sticky=(tk.W, tk.E), pady=5)
        output_frame.columnconfigure(0, weight=1)
        
        self.output_entry = ttk.Entry(output_frame, textvariable=self.output_var, width=50)
        self.output_entry.grid(row=0, column=0, sticky=(tk.W, tk.E), padx=(0, 5))
        
        ttk.Button(output_frame, text="浏览", command=self.browse_output_file).grid(row=0, column=1)
        
        # 转换按钮
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=2, column=0, columnspan=2, pady=20)
        
        self.convert_button = ttk.Button(button_frame, text="开始转换", command=self.start_conversion)
        self.convert_button.pack(side=tk.LEFT, padx=5)
        
        ttk.Button(button_frame, text="清空", command=self.clear_all).pack(side=tk.LEFT, padx=5)
        
        # 进度条
        self.progress_var = tk.StringVar(value="就绪")
        ttk.Label(main_frame, textvariable=self.progress_var).grid(row=3, column=0, columnspan=2, pady=5)
        
        self.progress_bar = ttk.Progressbar(main_frame, mode='indeterminate')
        self.progress_bar.grid(row=4, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=5)
        
        # 日志显示区域
        ttk.Label(main_frame, text="转换日志:").grid(row=5, column=0, sticky=tk.W, pady=(20, 5))
        
        log_frame = ttk.Frame(main_frame)
        log_frame.grid(row=6, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=5)
        log_frame.columnconfigure(0, weight=1)
        log_frame.rowconfigure(0, weight=1)
        main_frame.rowconfigure(6, weight=1)
        
        self.log_text = scrolledtext.ScrolledText(log_frame, height=15, width=70)
        self.log_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # 状态栏
        self.status_var = tk.StringVar(value="就绪")
        status_bar = ttk.Label(main_frame, textvariable=self.status_var, relief=tk.SUNKEN)
        status_bar.grid(row=7, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(10, 0))
        
    def browse_input_file(self):
        """浏览输入文件"""
        filename = filedialog.askopenfilename(
            title="选择CHM文件",
            filetypes=[("CHM文件", "*.chm"), ("所有文件", "*.*")]
        )
        if filename:
            self.input_var.set(filename)
            # 自动设置输出文件名
            if not self.output_var.get():
                output_path = os.path.splitext(filename)[0] + '.txt'
                self.output_var.set(output_path)
    
    def browse_output_file(self):
        """浏览输出文件"""
        filename = filedialog.asksaveasfilename(
            title="保存TXT文件",
            defaultextension=".txt",
            filetypes=[("文本文件", "*.txt"), ("所有文件", "*.*")]
        )
        if filename:
            self.output_var.set(filename)
    
    def clear_all(self):
        """清空所有输入"""
        self.input_var.set("")
        self.output_var.set("")
        self.log_text.delete(1.0, tk.END)
        self.progress_var.set("就绪")
        self.status_var.set("就绪")
    
    def log_message(self, message):
        """添加日志消息"""
        self.log_text.insert(tk.END, f"{message}\n")
        self.log_text.see(tk.END)
        self.root.update_idletasks()
    
    def start_conversion(self):
        """开始转换"""
        input_file = self.input_var.get().strip()
        output_file = self.output_var.get().strip()
        
        # 验证输入
        if not input_file:
            messagebox.showerror("错误", "请选择CHM文件")
            return
        
        if not os.path.exists(input_file):
            messagebox.showerror("错误", "CHM文件不存在")
            return
        
        if not input_file.lower().endswith('.chm'):
            messagebox.showerror("错误", "请选择CHM格式文件")
            return
        
        if not output_file:
            messagebox.showerror("错误", "请指定输出文件路径")
            return
        
        # 清空日志
        self.log_text.delete(1.0, tk.END)
        
        # 禁用转换按钮
        self.convert_button.config(state='disabled')
        
        # 启动进度条
        self.progress_bar.start()
        self.progress_var.set("正在转换...")
        self.status_var.set("转换中")
        
        # 在新线程中执行转换
        thread = threading.Thread(target=self.convert_thread, args=(input_file, output_file))
        thread.daemon = True
        thread.start()
    
    def convert_thread(self, input_file, output_file):
        """转换线程"""
        try:
            self.log_message(f"开始转换: {input_file}")
            self.log_message(f"输出文件: {output_file}")
            self.log_message("-" * 50)
            
            # 执行转换
            success = self.converter.convert(input_file, output_file)
            
            if success:
                self.log_message("-" * 50)
                self.log_message("转换成功完成!")
                
                # 显示文件信息
                if os.path.exists(output_file):
                    file_size = os.path.getsize(output_file)
                    self.log_message(f"输出文件大小: {file_size:,} 字节")
                
                # 询问是否打开输出文件
                self.root.after(0, lambda: self.show_success_dialog(output_file))
            else:
                self.log_message("-" * 50)
                self.log_message("转换失败!")
                self.root.after(0, lambda: messagebox.showerror("错误", "转换失败，请查看日志"))
                
        except Exception as e:
            self.log_message(f"转换过程中发生错误: {e}")
            self.root.after(0, lambda: messagebox.showerror("错误", f"转换失败: {e}"))
        
        finally:
            # 恢复界面状态
            self.root.after(0, self.conversion_finished)
    
    def show_success_dialog(self, output_file):
        """显示成功对话框"""
        result = messagebox.askyesno("转换成功", f"转换完成!\n\n是否打开输出文件?\n{output_file}")
        if result:
            try:
                os.system(f'open "{output_file}"')
            except:
                messagebox.showinfo("提示", f"请手动打开文件: {output_file}")
    
    def conversion_finished(self):
        """转换完成后的界面恢复"""
        self.progress_bar.stop()
        self.progress_var.set("转换完成")
        self.status_var.set("就绪")
        self.convert_button.config(state='normal')


def main():
    """主函数"""
    root = tk.Tk()
    app = CHMToTXTGUI(root)
    
    # 设置窗口图标（如果有的话）
    try:
        root.iconbitmap('icon.ico')
    except:
        pass
    
    # 居中显示窗口
    root.update_idletasks()
    x = (root.winfo_screenwidth() // 2) - (root.winfo_width() // 2)
    y = (root.winfo_screenheight() // 2) - (root.winfo_height() // 2)
    root.geometry(f"+{x}+{y}")
    
    root.mainloop()


if __name__ == '__main__':
    main()

