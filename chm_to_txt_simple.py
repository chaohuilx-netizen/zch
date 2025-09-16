#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CHM文件导出为TXT工具 - 简化交互版本
不依赖tkinter，使用简单的命令行交互
"""

import os
import sys
from chm_to_txt import CHMToTXTConverter


def get_file_path(prompt, file_type="文件"):
    """获取文件路径"""
    while True:
        path = input(f"{prompt}: ").strip()
        if not path:
            print("❌ 路径不能为空，请重新输入")
            continue
        
        # 处理拖拽文件（去除引号）
        path = path.strip('"').strip("'")
        
        if not os.path.exists(path):
            print(f"❌ {file_type}不存在: {path}")
            continue
            
        return path


def get_output_path(input_path, extension='.txt'):
    """获取输出路径"""
    # 确保输入路径是字符串
    input_path = str(input_path).strip()
    
    # 获取文件名（不包含扩展名）
    base_name = os.path.splitext(os.path.basename(input_path))[0]
    
    # 获取目录路径
    dir_path = os.path.dirname(input_path)
    
    # 构建默认输出路径
    if dir_path:
        default_output = os.path.join(dir_path, base_name + extension)
    else:
        default_output = base_name + extension
    
    while True:
        output = input(f"输出文件路径 (直接回车使用默认: {default_output}): ").strip()
        
        if not output:
            return default_output
        
        # 处理拖拽文件（去除引号）
        output = output.strip('"').strip("'")
        
        # 检查目录是否存在
        output_dir = os.path.dirname(output)
        if output_dir and not os.path.exists(output_dir):
            print(f"❌ 输出目录不存在: {output_dir}")
            continue
            
        return output


def show_menu():
    """显示主菜单"""
    print("\n" + "=" * 60)
    print("🔧 CHM文件转换工具")
    print("=" * 60)
    print("1. 转换单个CHM文件为TXT")
    print("2. 转换单个CHM文件为HTML")
    print("3. 转换单个CHM文件为网站")
    print("4. 批量转换CHM文件为TXT")
    print("5. 批量转换CHM文件为HTML")
    print("6. 批量转换CHM文件为网站")
    print("7. 查看帮助")
    print("8. 退出")
    print("=" * 60)


def convert_single_file_txt():
    """转换单个文件为TXT"""
    print("\n📁 转换单个CHM文件为TXT")
    print("-" * 40)
    
    try:
        # 获取输入文件
        input_file = get_file_path("请输入CHM文件路径")
        
        if not input_file.lower().endswith('.chm'):
            print("❌ 请选择CHM格式文件")
            return False
        
        # 获取输出文件
        output_file = get_output_path(input_file)
        
        # 确认转换
        print(f"\n📋 转换信息:")
        print(f"   输入文件: {input_file}")
        print(f"   输出文件: {output_file}")
        
        confirm = input("\n确认开始转换? (y/N): ").strip().lower()
        if confirm not in ['y', 'yes', '是']:
            print("❌ 取消转换")
            return False
        
        # 执行转换
        print(f"\n🚀 开始转换...")
        converter = CHMToTXTConverter()
        success = converter.convert(input_file, output_file)
        
        if success:
            print(f"\n✅ 转换成功!")
            if os.path.exists(output_file):
                file_size = os.path.getsize(output_file)
                print(f"📊 输出文件大小: {file_size:,} 字节")
            
            # 询问是否打开文件
            open_file = input("\n是否打开输出文件? (y/N): ").strip().lower()
            if open_file in ['y', 'yes', '是']:
                try:
                    os.system(f'open "{output_file}"')
                except:
                    print(f"请手动打开文件: {output_file}")
        else:
            print(f"\n❌ 转换失败!")
        
        return success
        
    except KeyboardInterrupt:
        print(f"\n❌ 用户取消操作")
        return False
    except Exception as e:
        print(f"\n❌ 转换过程中发生错误: {e}")
        return False


def convert_single_file_html():
    """转换单个文件为HTML"""
    print("\n📁 转换单个CHM文件为HTML")
    print("-" * 40)
    
    try:
        # 获取输入文件
        input_file = get_file_path("请输入CHM文件路径")
        
        if not input_file.lower().endswith('.chm'):
            print("❌ 请选择CHM格式文件")
            return False
        
        # 获取输出目录
        output_dir = get_output_path(input_file, '_html')
        
        # 确认转换
        print(f"\n📋 转换信息:")
        print(f"   输入文件: {input_file}")
        print(f"   输出目录: {output_dir}")
        
        confirm = input("\n确认开始转换? (y/N): ").strip().lower()
        if confirm not in ['y', 'yes', '是']:
            print("❌ 取消转换")
            return False
        
        # 执行转换
        print(f"\n🚀 开始转换...")
        from chm_to_html import CHMToHTMLConverter
        converter = CHMToHTMLConverter()
        success = converter.convert(input_file, output_dir)
        
        if success:
            print(f"\n✅ 转换成功!")
            index_file = os.path.join(output_dir, 'index.html')
            if os.path.exists(index_file):
                print(f"📊 输出目录: {output_dir}")
                print(f"🌐 请打开 {index_file} 查看结果")
            
            # 询问是否打开文件
            open_file = input("\n是否打开输出目录? (y/N): ").strip().lower()
            if open_file in ['y', 'yes', '是']:
                try:
                    os.system(f'open "{output_dir}"')
                except:
                    print(f"请手动打开目录: {output_dir}")
        else:
            print(f"\n❌ 转换失败!")
        
        return success
        
    except KeyboardInterrupt:
        print(f"\n❌ 用户取消操作")
        return False
    except Exception as e:
        print(f"\n❌ 转换过程中发生错误: {e}")
        return False


def convert_batch_files_txt():
    """批量转换文件为TXT"""
    print("\n📁 批量转换CHM文件为TXT")
    print("-" * 40)
    
    try:
        # 获取目录路径
        directory = get_file_path("请输入包含CHM文件的目录路径", "目录")
        
        if not os.path.isdir(directory):
            print("❌ 请输入有效的目录路径")
            return False
        
        # 查找CHM文件
        chm_files = []
        for file in os.listdir(directory):
            if file.lower().endswith('.chm'):
                chm_files.append(os.path.join(directory, file))
        
        if not chm_files:
            print("❌ 目录中没有找到CHM文件")
            return False
        
        print(f"\n📋 找到 {len(chm_files)} 个CHM文件:")
        for i, file in enumerate(chm_files, 1):
            print(f"   {i}. {os.path.basename(file)}")
        
        # 确认转换
        confirm = input(f"\n确认转换这 {len(chm_files)} 个文件? (y/N): ").strip().lower()
        if confirm not in ['y', 'yes', '是']:
            print("❌ 取消批量转换")
            return False
        
        # 执行批量转换
        print(f"\n🚀 开始批量转换...")
        converter = CHMToTXTConverter()
        success_count = 0
        
        for i, chm_file in enumerate(chm_files, 1):
            print(f"\n📄 转换文件 {i}/{len(chm_files)}: {os.path.basename(chm_file)}")
            output_file = os.path.splitext(chm_file)[0] + '.txt'
            
            if converter.convert(chm_file, output_file):
                success_count += 1
                print(f"   ✅ 转换成功")
            else:
                print(f"   ❌ 转换失败")
        
        print(f"\n📊 批量转换完成: {success_count}/{len(chm_files)} 个文件转换成功")
        return success_count > 0
        
    except KeyboardInterrupt:
        print(f"\n❌ 用户取消操作")
        return False
    except Exception as e:
        print(f"\n❌ 批量转换过程中发生错误: {e}")
        return False


def convert_single_file_website():
    """转换单个文件为网站"""
    print("\n📁 转换单个CHM文件为网站")
    print("-" * 40)
    
    try:
        # 获取输入文件
        input_file = get_file_path("请输入CHM文件路径")
        
        if not input_file.lower().endswith('.chm'):
            print("❌ 请选择CHM格式文件")
            return False
        
        # 获取输出目录
        output_dir = get_output_path(input_file, '_website')
        
        # 确认转换
        print(f"\n📋 转换信息:")
        print(f"   输入文件: {input_file}")
        print(f"   输出目录: {output_dir}")
        print(f"   功能: 生成完整网站，包含索引、搜索、图片等")
        
        confirm = input("\n确认开始转换? (y/N): ").strip().lower()
        if confirm not in ['y', 'yes', '是']:
            print("❌ 取消转换")
            return False
        
        # 导入网站转换器
        from chm_to_website import CHMToWebsiteConverter
        converter = CHMToWebsiteConverter()
        
        # 执行转换
        print("\n🔄 开始转换...")
        success = converter.convert(input_file, output_dir)
        
        if success:
            print(f"\n✅ 网站转换成功!")
            print(f"📁 输出目录: {output_dir}")
            print(f"🌐 打开 {output_dir}/index.html 在浏览器中查看")
            return True
        else:
            print("\n❌ 网站转换失败!")
            return False
            
    except Exception as e:
        print(f"\n❌ 转换过程中出现错误: {e}")
        return False


def convert_batch_files_html():
    """批量转换文件为HTML"""
    print("\n📁 批量转换CHM文件为HTML")
    print("-" * 40)
    
    try:
        # 获取目录路径
        directory = get_file_path("请输入包含CHM文件的目录路径", "目录")
        
        if not os.path.isdir(directory):
            print("❌ 请输入有效的目录路径")
            return False
        
        # 查找CHM文件
        chm_files = []
        for file in os.listdir(directory):
            if file.lower().endswith('.chm'):
                chm_files.append(os.path.join(directory, file))
        
        if not chm_files:
            print("❌ 目录中没有找到CHM文件")
            return False
        
        print(f"\n📋 找到 {len(chm_files)} 个CHM文件:")
        for i, file in enumerate(chm_files, 1):
            print(f"   {i}. {os.path.basename(file)}")
        
        # 确认转换
        confirm = input(f"\n确认转换这 {len(chm_files)} 个文件? (y/N): ").strip().lower()
        if confirm not in ['y', 'yes', '是']:
            print("❌ 取消批量转换")
            return False
        
        # 执行批量转换
        print(f"\n🚀 开始批量转换...")
        from chm_to_html import CHMToHTMLConverter
        converter = CHMToHTMLConverter()
        success_count = 0
        
        for i, chm_file in enumerate(chm_files, 1):
            print(f"\n📄 转换文件 {i}/{len(chm_files)}: {os.path.basename(chm_file)}")
            output_dir = os.path.splitext(chm_file)[0] + '_html'
            
            if converter.convert(chm_file, output_dir):
                success_count += 1
                print(f"   ✅ 转换成功")
            else:
                print(f"   ❌ 转换失败")
        
        print(f"\n📊 批量转换完成: {success_count}/{len(chm_files)} 个文件转换成功")
        return success_count > 0
        
    except KeyboardInterrupt:
        print(f"\n❌ 用户取消操作")
        return False
    except Exception as e:
        print(f"\n❌ 批量转换过程中发生错误: {e}")
        return False


def convert_batch_files_website():
    """批量转换文件为网站"""
    print("\n📁 批量转换CHM文件为网站")
    print("-" * 40)
    
    try:
        # 获取目录路径
        directory = get_file_path("请输入包含CHM文件的目录路径", "目录")
        
        if not os.path.isdir(directory):
            print("❌ 请输入有效的目录路径")
            return False
        
        # 查找CHM文件
        chm_files = []
        for file in os.listdir(directory):
            if file.lower().endswith('.chm'):
                chm_files.append(os.path.join(directory, file))
        
        if not chm_files:
            print("❌ 目录中没有找到CHM文件")
            return False
        
        print(f"\n📋 找到 {len(chm_files)} 个CHM文件:")
        for i, file in enumerate(chm_files, 1):
            print(f"   {i}. {os.path.basename(file)}")
        
        # 确认转换
        confirm = input(f"\n确认批量转换为网站? (y/N): ").strip().lower()
        if confirm not in ['y', 'yes', '是']:
            print("❌ 取消批量转换")
            return False
        
        # 导入网站转换器
        from chm_to_website import CHMToWebsiteConverter
        converter = CHMToWebsiteConverter()
        
        # 批量转换
        success_count = 0
        for i, chm_file in enumerate(chm_files, 1):
            print(f"\n🔄 转换第 {i}/{len(chm_files)} 个文件: {os.path.basename(chm_file)}")
            
            # 生成输出目录名
            base_name = os.path.splitext(os.path.basename(chm_file))[0]
            output_dir = os.path.join(directory, f"{base_name}_website")
            
            # 执行转换
            success = converter.convert(chm_file, output_dir)
            
            if success:
                print(f"✅ 转换成功: {output_dir}")
                success_count += 1
            else:
                print(f"❌ 转换失败: {chm_file}")
        
        print(f"\n📊 批量转换完成: {success_count}/{len(chm_files)} 个文件转换成功")
        return success_count > 0
        
    except KeyboardInterrupt:
        print(f"\n❌ 用户取消操作")
        return False
    except Exception as e:
        print(f"\n❌ 批量转换过程中发生错误: {e}")
        return False


def show_help():
    """显示帮助信息"""
    print("\n📖 使用帮助")
    print("-" * 40)
    print("🔧 CHM文件转换工具")
    print()
    print("📋 功能说明:")
    print("   • 将CHM（Compiled HTML Help）文件转换为TXT、HTML或网站格式")
    print("   • 支持单个文件和批量转换")
    print("   • 自动检测文件编码")
    print("   • TXT格式：保留文件结构和层次")
    print("   • HTML格式：保留原始样式和链接，生成可浏览的网页")
    print("   • 网站格式：生成完整网站，包含索引、搜索、图片等")
    print()
    print("📁 使用方法:")
    print("   1. 选择转换模式（单个/批量）")
    print("   2. 输入CHM文件路径（支持拖拽文件）")
    print("   3. 确认转换信息")
    print("   4. 等待转换完成")
    print()
    print("💡 使用技巧:")
    print("   • 可以直接拖拽CHM文件到终端")
    print("   • 输出文件会自动命名为原文件名.txt")
    print("   • 支持中文路径和文件名")
    print()
    print("⚠️  注意事项:")
    print("   • 确保已安装7zip工具: brew install p7zip")
    print("   • 确保已安装Python依赖: pip3 install -r requirements.txt")
    print("   • 转换大文件可能需要较长时间")


def main():
    """主函数"""
    print("🔧 CHM文件导出为TXT工具")
    print("版本: 1.0.0")
    print("作者: AI Assistant")
    
    # 检查依赖
    try:
        import chardet
        import bs4
        import lxml
    except ImportError as e:
        print(f"\n❌ 缺少依赖库: {e}")
        print("请运行: pip3 install -r requirements.txt")
        return
    
    # 检查7zip
    try:
        import subprocess
        result = subprocess.run(['7z'], capture_output=True, text=True)
    except FileNotFoundError:
        print("\n❌ 未找到7zip工具")
        print("请运行: brew install p7zip")
        return
    
    print("✅ 环境检查通过")
    
    # 主循环
    while True:
        try:
            show_menu()
            choice = input("请选择操作 (1-8): ").strip()
            
            if choice == '1':
                convert_single_file_txt()
            elif choice == '2':
                convert_single_file_html()
            elif choice == '3':
                convert_single_file_website()
            elif choice == '4':
                convert_batch_files_txt()
            elif choice == '5':
                convert_batch_files_html()
            elif choice == '6':
                convert_batch_files_website()
            elif choice == '7':
                show_help()
            elif choice == '8':
                print("\n👋 感谢使用，再见!")
                break
            else:
                print("\n❌ 无效选择，请输入1-8")
                
        except KeyboardInterrupt:
            print(f"\n\n👋 感谢使用，再见!")
            break
        except Exception as e:
            print(f"\n❌ 发生错误: {e}")


if __name__ == '__main__':
    main()

