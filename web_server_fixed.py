"""
Исправленный запуск веб-сервера
Использует минимальные настройки для максимальной совместимости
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
    
    # Устанавливаем переменные окружения
    os.environ["FLET_SERVER_PORT"] = str(port)
    os.environ["FLET_UPLOAD_ROOT_DIR"] = upload_dir  # Директория для загрузок
    # Не устанавливаем FLET_SERVER_IP - пусть Flet сам решит
    
    print("=" * 50)
    print("Запуск фоторедактора (исправленный вариант)...")
    print("=" * 50)
    print(f"\n✅ Сервер будет доступен на:")
    print(f"   http://localhost:{port}")
    print("\nДля остановки нажмите Ctrl+C")
    print("=" * 50)
    
    try:
        print("\n⏳ Запуск сервера Flet...")
        print("   Подождите несколько секунд...\n")
        
        # Пробуем самый простой вариант - без указания host и view
        # Flet сам определит оптимальные настройки
        ft.app(
            target=main,
            port=port
            # Не указываем host и view - пусть Flet сам решит
        )
    except KeyboardInterrupt:
        print("\n\n✅ Сервер остановлен.")
    except Exception as e:
        print(f"\n❌ ОШИБКА при запуске: {e}")
        print("\nПопробуйте другие варианты:")
        print("  1. python web_server_local.py")
        print("  2. python web_server_simple.py")
        import traceback
        traceback.print_exc()
        sys.exit(1)

