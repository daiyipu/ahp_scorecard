#!/usr/bin/env python3
"""
启动脚本 - 层次综合模糊法评分卡系统
"""

import subprocess
import sys
import os
import platform

def check_environment():
    """检查Python环境"""
    print("检查Python环境...")
    
    # 检查Python版本
    if sys.version_info < (3, 8):
        print("错误：需要Python 3.8或更高版本")
        print(f"当前Python版本: {sys.version}")
        return False
    
    print(f"✓ Python版本: {sys.version}")
    return True

def install_dependencies():
    """安装项目依赖"""
    print("安装项目依赖...")
    
    try:
        # 使用当前Python解释器安装依赖
        subprocess.check_call([
            sys.executable, "-m", "pip", "install", "-r", "requirements.txt"
        ])
        print("✓ 依赖安装完成")
        return True
    except subprocess.CalledProcessError as e:
        print(f"✗ 依赖安装失败: {e}")
        return False
    except Exception as e:
        print(f"✗ 安装过程中出现错误: {e}")
        return False

def check_dependencies():
    """检查关键依赖是否已安装"""
    required_packages = ["streamlit", "numpy", "pandas", "matplotlib"]
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package)
            print(f"✓ {package} 已安装")
        except ImportError:
            print(f"✗ {package} 未安装")
            missing_packages.append(package)
    
    return missing_packages

def main():
    """主函数 - 启动应用程序"""
    print("=" * 60)
    print("       层次综合模糊法评分卡系统")
    print("=" * 60)
    
    # 检查环境
    if not check_environment():
        return
    
    # 检查依赖
    missing_packages = check_dependencies()
    
    # 如果有缺失的依赖，尝试安装
    if missing_packages:
        print(f"\n发现缺失的依赖包: {', '.join(missing_packages)}")
        answer = input("是否自动安装依赖？(y/n): ").strip().lower()
        
        if answer in ['y', 'yes', '是']:
            if not install_dependencies():
                print("依赖安装失败，请手动运行: pip install -r requirements.txt")
                return
        else:
            print("请手动安装依赖: pip install -r requirements.txt")
            return
    
    print("\n" + "=" * 60)
    print("启动系统...")
    print("系统将在浏览器中打开 http://localhost:8501")
    print("按 Ctrl+C 停止服务")
    print("=" * 60)
    
    try:
        # 启动Streamlit应用
        subprocess.call([
            sys.executable, "-m", "streamlit", "run", "streamlit_app.py",
            "--server.port", "8501",
            "--server.address", "localhost"
        ])
    except KeyboardInterrupt:
        print("\n系统已停止")
    except Exception as e:
        print(f"启动失败: {e}")
        print("\n如果遇到问题，请尝试:")
        print("1. 检查端口8501是否被占用")
        print("2. 手动运行: streamlit run streamlit_app.py")
        print("3. 查看requirements.txt中的依赖是否全部安装")

if __name__ == "__main__":
    main()