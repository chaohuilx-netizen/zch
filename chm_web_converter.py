#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CHM文件转换工具 - Web界面版本
支持上传CHM文件并转换为TXT、HTML或网站格式
"""

import os
import sys
import tempfile
import shutil
from flask import Flask, request, render_template, jsonify, send_file, flash, redirect, url_for
from werkzeug.utils import secure_filename
import zipfile
from datetime import datetime

# 导入转换器
from chm_to_txt import CHMToTXTConverter
from chm_to_html import CHMToHTMLConverter
from chm_to_website import CHMToWebsiteConverter

app = Flask(__name__)
app.secret_key = 'chm_converter_secret_key_2024'

# 配置
UPLOAD_FOLDER = 'uploads'
OUTPUT_FOLDER = 'outputs'
ALLOWED_EXTENSIONS = {'chm'}

# 创建必要的目录
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(OUTPUT_FOLDER, exist_ok=True)

def allowed_file(filename):
    """检查文件扩展名是否允许"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def get_file_size(file_path):
    """获取文件大小（人类可读格式）"""
    size = os.path.getsize(file_path)
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size < 1024.0:
            return f"{size:.1f} {unit}"
        size /= 1024.0
    return f"{size:.1f} TB"

def get_output_info(output_path):
    """获取输出文件/目录信息"""
    if os.path.isfile(output_path):
        return {
            'type': 'file',
            'name': os.path.basename(output_path),
            'size': get_file_size(output_path),
            'path': output_path
        }
    elif os.path.isdir(output_path):
        # 计算目录大小
        total_size = 0
        file_count = 0
        for root, dirs, files in os.walk(output_path):
            for file in files:
                file_path = os.path.join(root, file)
                total_size += os.path.getsize(file_path)
                file_count += 1
        
        return {
            'type': 'directory',
            'name': os.path.basename(output_path),
            'size': get_file_size(output_path),
            'file_count': file_count,
            'path': output_path
        }
    return None

@app.route('/')
def index():
    """主页"""
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_file():
    """上传文件并转换"""
    try:
        if 'file' not in request.files:
            return jsonify({'success': False, 'message': '没有选择文件'})
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'success': False, 'message': '没有选择文件'})
        
        if not allowed_file(file.filename):
            return jsonify({'success': False, 'message': '只支持CHM格式文件'})
        
        # 获取转换格式
        format_type = request.form.get('format', 'txt')
        if format_type not in ['txt', 'html', 'website']:
            return jsonify({'success': False, 'message': '不支持的转换格式'})
        
        # 保存上传的文件
        filename = secure_filename(file.filename)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"{timestamp}_{filename}"
        file_path = os.path.join(UPLOAD_FOLDER, filename)
        file.save(file_path)
        
        # 生成输出路径
        base_name = os.path.splitext(filename)[0]
        if format_type == 'txt':
            output_path = os.path.join(OUTPUT_FOLDER, f"{base_name}.txt")
        elif format_type == 'html':
            output_path = os.path.join(OUTPUT_FOLDER, f"{base_name}_html")
        else:  # website
            output_path = os.path.join(OUTPUT_FOLDER, f"{base_name}_website")
        
        # 执行转换
        success = False
        converter = None
        
        if format_type == 'txt':
            converter = CHMToTXTConverter()
            success = converter.convert(file_path, output_path)
        elif format_type == 'html':
            converter = CHMToHTMLConverter()
            success = converter.convert(file_path, output_path)
        else:  # website
            converter = CHMToWebsiteConverter()
            success = converter.convert(file_path, output_path)
        
        if success:
            # 获取输出信息
            output_info = get_output_info(output_path)
            
            # 清理上传文件
            os.remove(file_path)
            
            return jsonify({
                'success': True,
                'message': '转换成功！',
                'output': output_info,
                'format': format_type
            })
        else:
            # 清理上传文件
            os.remove(file_path)
            return jsonify({'success': False, 'message': '转换失败，请检查文件格式'})
            
    except Exception as e:
        # 清理上传文件（如果存在）
        if 'file_path' in locals() and os.path.exists(file_path):
            os.remove(file_path)
        
        return jsonify({'success': False, 'message': f'转换过程中发生错误: {str(e)}'})

@app.route('/download/<path:filename>')
def download_file(filename):
    """下载文件"""
    try:
        file_path = os.path.join(OUTPUT_FOLDER, filename)
        
        if os.path.isfile(file_path):
            return send_file(file_path, as_attachment=True)
        elif os.path.isdir(file_path):
            # 创建ZIP文件
            zip_path = f"{file_path}.zip"
            with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
                for root, dirs, files in os.walk(file_path):
                    for file in files:
                        file_path_full = os.path.join(root, file)
                        arcname = os.path.relpath(file_path_full, file_path)
                        zipf.write(file_path_full, arcname)
            
            return send_file(zip_path, as_attachment=True, download_name=f"{filename}.zip")
        else:
            return jsonify({'error': '文件不存在'}), 404
            
    except Exception as e:
        return jsonify({'error': f'下载失败: {str(e)}'}), 500

@app.route('/list')
def list_outputs():
    """列出所有输出文件"""
    try:
        outputs = []
        for item in os.listdir(OUTPUT_FOLDER):
            item_path = os.path.join(OUTPUT_FOLDER, item)
            if os.path.exists(item_path):
                info = get_output_info(item_path)
                if info:
                    info['created'] = datetime.fromtimestamp(os.path.getctime(item_path)).strftime('%Y-%m-%d %H:%M:%S')
                    outputs.append(info)
        
        # 按创建时间排序（最新的在前）
        outputs.sort(key=lambda x: x['created'], reverse=True)
        
        return jsonify({'success': True, 'outputs': outputs})
        
    except Exception as e:
        return jsonify({'success': False, 'message': f'获取文件列表失败: {str(e)}'})

@app.route('/delete/<path:filename>')
def delete_file(filename):
    """删除文件"""
    try:
        file_path = os.path.join(OUTPUT_FOLDER, filename)
        
        if os.path.exists(file_path):
            if os.path.isfile(file_path):
                os.remove(file_path)
            elif os.path.isdir(file_path):
                shutil.rmtree(file_path)
            
            return jsonify({'success': True, 'message': '删除成功'})
        else:
            return jsonify({'success': False, 'message': '文件不存在'})
            
    except Exception as e:
        return jsonify({'success': False, 'message': f'删除失败: {str(e)}'})

if __name__ == '__main__':
    print("🚀 CHM转换工具Web界面启动中...")
    print("=" * 50)
    print("📁 上传目录:", os.path.abspath(UPLOAD_FOLDER))
    print("📁 输出目录:", os.path.abspath(OUTPUT_FOLDER))
    print("🌐 访问地址: http://localhost:8080")
    print("=" * 50)
    
    app.run(debug=True, host='0.0.0.0', port=8080)
