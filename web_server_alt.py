"""
Альтернативный способ запуска веб-сервера
Использует переменные окружения для настройки Flet
"""
import os
import flet as ft
from main import main
import socket
import webbrowser
import time
import sys

def get_local_ip():
    """Получает локальный IP-адрес"""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except:
        return "localhost"

if __name__ == "__main__":
    port = 1234
    local_ip = get_local_ip()
    
    print("=" * 50)
    print("Запуск фоторедактора через flet run...")
    print("=" * 50)
    print(f"\n✅ Сервер будет доступен на:")
    print(f"   Локально: http://localhost:{port}")
    print(f"   Из сети:  http://{local_ip}:{port}")
    print("\nДля остановки нажмите Ctrl+C")
    print("=" * 50)
    
    # Создаем директорию для загрузок, если её нет
    upload_dir = os.path.join(os.getcwd(), "uploads")
    if not os.path.exists(upload_dir):
        os.makedirs(upload_dir)
        print(f"✅ Создана директория для загрузок: {upload_dir}")
    
    # Устанавливаем переменные окружения ДО запуска
    os.environ["FLET_SERVER_PORT"] = str(port)
    os.environ["FLET_SERVER_IP"] = "0.0.0.0"
    os.environ["FLET_UPLOAD_ROOT_DIR"] = upload_dir  # Директория для загрузок
    
    # Не открываем браузер автоматически - Flet сам откроет его
    # Если нужно открыть вручную, раскомментируйте код ниже:
    # def open_browser():
    #     time.sleep(3)
    #     webbrowser.open(f"http://localhost:{port}")
    # import threading
    # browser_thread = threading.Thread(target=open_browser, daemon=True)
    # browser_thread.start()
    
    try:
        # Запускаем напрямую через Python
        print("\n⏳ Запуск сервера...")
        print("   Подождите несколько секунд...\n")
        
        ft.app(
            target=main,
            view=ft.AppView.WEB_BROWSER,
            port=port,
            host="0.0.0.0",
            web_renderer=ft.WebRenderer.AUTO
        )
    except KeyboardInterrupt:
        print("\n\n✅ Сервер остановлен.")
    except FileNotFoundError:
        print("\n❌ ОШИБКА: Не найден модуль flet")
        print("Установите зависимости: pip install -r requirements.txt")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ ОШИБКА: {e}")
        print("\nПопробуйте запустить: python web_server.py")
        sys.exit(1)

