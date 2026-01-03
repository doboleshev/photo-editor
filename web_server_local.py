"""
Локальный запуск веб-сервера (только для этого компьютера)
Использует host="127.0.0.1" вместо "0.0.0.0" для решения проблем с подключением
"""
import os
import flet as ft
from main import main
import sys
import webbrowser
import time

if __name__ == "__main__":
    port = 1234
    
    # Создаем директорию для загрузок, если её нет
    upload_dir = os.path.join(os.getcwd(), "uploads")
    if not os.path.exists(upload_dir):
        os.makedirs(upload_dir)
        print(f"✅ Создана директория для загрузок: {upload_dir}")
    
    # Устанавливаем переменные окружения ДО запуска
    os.environ["FLET_SERVER_PORT"] = str(port)
    os.environ["FLET_SERVER_IP"] = "127.0.0.1"
    os.environ["FLET_UPLOAD_ROOT_DIR"] = upload_dir  # Директория для загрузок
    
    print("=" * 50)
    print("Запуск фоторедактора (локальный режим)...")
    print("=" * 50)
    print(f"\n✅ Сервер будет доступен только локально:")
    print(f"   http://localhost:{port}")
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
        # Запуск в локальном режиме (только этот компьютер)
        # Используем 127.0.0.1 вместо 0.0.0.0 для решения проблем с подключением
        print("\n⏳ Запуск сервера Flet...")
        print("   Подождите несколько секунд...\n")
        
        ft.app(
            target=main,
            view=ft.AppView.WEB_BROWSER,
            port=port,
            host="127.0.0.1",  # Только локальный доступ
            web_renderer=ft.WebRenderer.AUTO  # AUTO для лучшей совместимости
        )
    except KeyboardInterrupt:
        print("\n\n✅ Сервер остановлен.")
    except Exception as e:
        print(f"\n❌ ОШИБКА при запуске: {e}")
        print("\nПопробуйте:")
        print("  1. python web_server_alt.py")
        print("  2. python test_server.py")
        import traceback
        traceback.print_exc()
        sys.exit(1)

