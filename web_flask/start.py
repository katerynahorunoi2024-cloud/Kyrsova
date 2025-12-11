#!/usr/bin/env python
"""
Start script for SocialVibe Web Application
"""

import os
import sys
import subprocess
import time

def check_python_version():
    """Check if Python version is 3.7+"""
    if sys.version_info < (3, 7):
        print("❌ Python 3.7 або вище required!")
        return False
    print(f"✓ Python {sys.version_info.major}.{sys.version_info.minor} виявлено")
    return True

def check_dependencies():
    """Check if all dependencies are installed"""
    try:
        import flask
        import flask_session
        import requests
        print("✓ Всі залежності встановлені")
        return True
    except ImportError as e:
        print(f"❌ Відсутні залежності: {e}")
        print("Встановлюємо залежності...")
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
            print("✓ Залежності встановлено успішно")
            return True
        except subprocess.CalledProcessError:
            print("❌ Помилка встановлення залежностей")
            return False

def check_server():
    """Check if C++ server is running"""
    import requests
    try:
        response = requests.get("http://127.0.0.1:18080/api/users", timeout=2)
        print("✓ C++ сервер запущений")
        return True
    except requests.exceptions.RequestException:
        print("⚠️ C++ сервер не запущений!")
        print("   Запустіть C++ сервер перед використанням веб-додатку")
        return False

def start_app():
    """Start Flask application"""
    print("\n" + "="*50)
    print("🚀 Запуск SocialVibe Web Application")
    print("="*50 + "\n")
    
    if not check_python_version():
        return
    
    if not check_dependencies():
        print("\n⚠️ Не вдалося встановити залежності")
        print("Спробуйте вручну: pip install -r requirements.txt")
        return
    
    server_running = check_server()
    if not server_running:
        response = input("\nПродовжити без запущеного сервера? (y/n): ")
        if response.lower() != 'y':
            return
    
    print("\n" + "="*50)
    print("✨ Веб-додаток запускається...")
    print("="*50)
    print("\n📍 Відкрийте браузер і перейдіть на:")
    print("   🌐 http://localhost:5000")
    print("\n⌨️ Натисніть Ctrl+C для зупинки\n")
    print("="*50 + "\n")
    
    try:
        from app import app
        app.run(debug=True, host='0.0.0.0', port=5000)
    except KeyboardInterrupt:
        print("\n\n👋 Веб-додаток зупинено")
    except Exception as e:
        print(f"\n❌ Помилка запуску: {e}")

if __name__ == "__main__":
    start_app()
