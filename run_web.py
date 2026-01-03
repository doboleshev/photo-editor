"""
Альтернативный способ запуска веб-сервера
Использует flet run для веб-режима
"""
import subprocess
import sys
import os

if __name__ == "__main__":
    print("=" * 50)
    print("Запуск фоторедактора через flet run...")
    print("=" * 50)
    print("\nПриложение будет доступно по адресу:")
    print("  - Локально: http://localhost:8550")
    print("  - Из сети: http://ВАШ_IP:8550")
    print("\nДля остановки нажмите Ctrl+C")
    print("=" * 50)
    
    try:
        # Запускаем через flet run
        subprocess.run([
            sys.executable, "-m", "flet", "run", 
            "main.py",
            "--web",
            "--port", "8080",
            "--host", "0.0.0.0"
        ])
    except KeyboardInterrupt:
        print("\n\nСервер остановлен.")
    except Exception as e:
        print(f"\n❌ ОШИБКА: {e}")
        print("\nПопробуйте запустить напрямую: python web_server.py")

