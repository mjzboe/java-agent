#!/usr/bin/env python
"""
启动Web界面的简单脚本
"""
import subprocess
import sys
import os

def check_dependencies():
    """检查依赖"""
    try:
        import streamlit
        print("✅ Streamlit已安装")
    except ImportError:
        print("❌ Streamlit未安装，正在安装...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "streamlit"])
        print("✅ Streamlit安装完成")

def main():
    print("🚀 启动Java面试题RAG系统Web界面...")
    print("="*50)

    # 检查依赖
    check_dependencies()

    # 设置环境变量
    os.environ['PYTHONPATH'] = os.path.dirname(os.path.abspath(__file__))

    print("📍 访问地址: http://localhost:8501")
    print("⚠️  如果浏览器没有自动打开，请手动访问上述地址")
    print("="*50)

    # 启动Streamlit应用
    subprocess.check_call([
        sys.executable, "-m", "streamlit", "run",
        "web_app.py",
        "--server.address=0.0.0.0",
        "--server.port=8501",
        "--server.headless=true",
        "--server.runOnSave=true"
    ])

if __name__ == "__main__":
    main()