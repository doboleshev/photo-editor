"""
Простой запуск веб-сервера с использованием переменных окружения
Этот вариант часто решает проблему "Could not connected to Flet server"
"""
import os
import flet as ft
from main import main
import webbrowser
import time
import socket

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
    
    # Создаем директорию для загрузок, если её нет
    upload_dir = os.path.join(os.getcwd(), "uploads")
    if not os.path.exists(upload_dir):
        os.makedirs(upload_dir)
        print(f"✅ Создана директория для загрузок: {upload_dir}")
    
    # Устанавливаем переменные окружения ДО импорта flet
    os.environ["FLET_SERVER_PORT"] = str(port)
    os.environ["FLET_SERVER_IP"] = "0.0.0.0"
    os.environ["FLET_UPLOAD_ROOT_DIR"] = upload_dir  # Директория для загрузок
    
    print("=" * 50)
    print("Запуск фоторедактора (простой способ)...")
    print("=" * 50)
    print(f"\n✅ Сервер будет доступен на:")
    print(f"   Локально: http://localhost:{port}")
    print(f"   Из сети:  http://{local_ip}:{port}")
    print("\nДля остановки нажмите Ctrl+C")
    print("=" * 50)
    
    # Не открываем браузер автоматически - Flet сам откроет его
    # Если нужно открыть вручную, раскомментируйте код ниже:
    # def open_browser():
    #     time.sleep(3)
    #     webbrowser.open(f"http://localhost:{port}")
    # import threading
    # browser_thread = threading.Thread(target=open_browser, daemon=True)
    # browser_thread.start()
    
    try:
        print("\n⏳ Запуск сервера Flet...")
        print("   Подождите несколько секунд...\n")
        
        # Запускаем без указания view, чтобы Flet сам определил режим
        # или используем FLET_APP вместо WEB_BROWSER
        ft.app(
            target=main,
            view=ft.AppView.FLET_APP,  # FLET_APP может работать лучше
            port=port,
            host="0.0.0.0",
            web_renderer=ft.WebRenderer.AUTO
        )
    except KeyboardInterrupt:
        print("\n\n✅ Сервер остановлен.")
    except Exception as e:
        print(f"\n❌ ОШИБКА: {e}")
        print("\nПопробуйте:")
        print("  1. python web_server_local.py")
        print("  2. python main.py")
        import traceback
        traceback.print_exc()

