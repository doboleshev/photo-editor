"""
Специальная версия для работы с ngrok
Оптимизирована для работы через прокси/туннели
"""
import os
import flet as ft
from main import main
import sys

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
    os.environ["FLET_UPLOAD_ROOT_DIR"] = upload_dir
    
    print("=" * 60)
    print("Запуск фоторедактора для ngrok...")
    print("=" * 60)
    print(f"\n✅ Сервер запущен на порту {port}")
    print(f"   Локально: http://localhost:{port}")
    print(f"\n📋 Следующие шаги:")
    print(f"   1. В другом терминале запустите: ngrok http {port}")
    print(f"   2. Используйте URL от ngrok (не 127.0.0.1:4040!)")
    print(f"   3. Откройте URL от ngrok в браузере")
    print(f"\nДля остановки нажмите Ctrl+C")
    print("=" * 60)
    
    try:
        print("\n⏳ Запуск сервера Flet...")
        print("   Подождите несколько секунд...\n")
        
        # Используем CANVAS_KIT для лучшей работы через ngrok
        ft.app(
            target=main,
            view=ft.AppView.WEB_BROWSER,
            port=port,
            host="127.0.0.1",
            web_renderer=ft.WebRenderer.CANVAS_KIT  # Лучше работает через прокси
        )
    except KeyboardInterrupt:
        print("\n\n✅ Сервер остановлен.")
    except Exception as e:
        print(f"\n❌ ОШИБКА при запуске: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

