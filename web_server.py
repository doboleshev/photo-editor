"""
Веб-сервер для запуска фоторедактора в браузере
Запускает приложение на порту 1234 с доступом из других сетей
"""
import flet as ft
from main import main
import sys
import webbrowser
import time
import socket
import os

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
    print("=" * 50)
    print("Запуск фоторедактора в веб-режиме...")
    print("=" * 50)
    
    local_ip = get_local_ip()
    port = 1234
    
    # Создаем директорию для загрузок, если её нет
    upload_dir = os.path.join(os.getcwd(), "uploads")
    if not os.path.exists(upload_dir):
        os.makedirs(upload_dir)
        print(f"✅ Создана директория для загрузок: {upload_dir}")
    
    # Устанавливаем переменные окружения ДО запуска
    os.environ["FLET_SERVER_PORT"] = str(port)
    os.environ["FLET_SERVER_IP"] = "0.0.0.0"
    os.environ["FLET_UPLOAD_ROOT_DIR"] = upload_dir  # Директория для загрузок
    
    print(f"\n✅ Запуск сервера на порту {port}...")
    print(f"   Локально: http://localhost:{port}")
    print(f"   Из сети:  http://{local_ip}:{port}")
    print("\nОткройте один из адресов в браузере")
    print("Для остановки нажмите Ctrl+C")
    print("=" * 50)
    
    # Не открываем браузер автоматически - Flet сам откроет его
    # Если нужно открыть вручную, раскомментируйте код ниже:
    # def open_browser():
    #     time.sleep(2)
    #     webbrowser.open(f"http://localhost:{port}")
    # import threading
    # browser_thread = threading.Thread(target=open_browser, daemon=True)
    # browser_thread.start()
    
    try:
        # Запуск в веб-режиме с доступом из других сетей
        # Используем WEB_BROWSER для автоматического открытия браузера
        print("\n⏳ Запуск сервера Flet...")
        print("   Подождите несколько секунд...\n")
        
        # Пробуем использовать FLET_APP вместо WEB_BROWSER для лучшей совместимости
        # FLET_APP может работать лучше с host="0.0.0.0"
        ft.app(
            target=main,
            view=ft.AppView.FLET_APP,  # FLET_APP вместо WEB_BROWSER
            port=port,
            host="0.0.0.0",  # Доступ из других сетей
            web_renderer=ft.WebRenderer.AUTO
        )
    except OSError as e:
        if "Address already in use" in str(e) or "уже используется" in str(e) or "10048" in str(e):
            print(f"\n❌ ОШИБКА: Порт {port} уже занят!")
            print("Попробуйте:")
            print(f"  1. Закрыть другое приложение, использующее порт {port}")
            print("  2. Изменить порт в файле web_server.py")
            print(f"\nДля проверки занятых портов выполните:")
            print(f"  netstat -ano | findstr :{port}")
            sys.exit(1)
        else:
            print(f"\n❌ ОШИБКА: {e}")
            sys.exit(1)
    except KeyboardInterrupt:
        print("\n\n✅ Сервер остановлен.")
    except Exception as e:
        print(f"\n❌ ОШИБКА при запуске: {e}")
        print("\nПопробуйте:")
        print("  1. Убедитесь, что установлены все зависимости: pip install -r requirements.txt")
        print(f"  2. Проверьте, что порт {port} свободен")
        print("  3. Попробуйте запустить: python main.py")
        import traceback
        traceback.print_exc()
        sys.exit(1)

