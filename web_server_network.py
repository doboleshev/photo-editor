"""
Сетевой запуск через локальный сервер + проброс портов
Если прямой запуск с host="0.0.0.0" не работает, используйте этот вариант
"""
import os
import flet as ft
from main import main
import sys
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
    
    # Устанавливаем переменные окружения
    os.environ["FLET_SERVER_PORT"] = str(port)
    os.environ["FLET_UPLOAD_ROOT_DIR"] = upload_dir
    
    print("=" * 60)
    print("Запуск фоторедактора (сетевой доступ)")
    print("=" * 60)
    print(f"\n⚠️  ВАЖНО: Если возникает ошибка подключения,")
    print(f"   используйте web_server_local.py и настройте проброс портов")
    print(f"\n✅ Сервер будет доступен на:")
    print(f"   Локально: http://localhost:{port}")
    print(f"   Из сети:  http://{local_ip}:{port}")
    print(f"\n📋 Для доступа из интернета:")
    print(f"   1. Настройте проброс порта {port} на роутере")
    print(f"   2. Используйте ваш публичный IP")
    print(f"\nДля остановки нажмите Ctrl+C")
    print("=" * 60)
    
    try:
        print("\n⏳ Запуск сервера Flet...")
        print("   Подождите несколько секунд...\n")
        
        # Пробуем запустить с минимальными настройками
        # Не указываем host - пусть Flet сам решит
        ft.app(
            target=main,
            view=ft.AppView.WEB_BROWSER,
            port=port
            # Не указываем host - используем по умолчанию
        )
    except KeyboardInterrupt:
        print("\n\n✅ Сервер остановлен.")
    except Exception as e:
        print(f"\n❌ ОШИБКА при запуске: {e}")
        print("\n💡 РЕШЕНИЕ:")
        print("   1. Запустите локальный сервер: python web_server_local.py")
        print("   2. Настройте проброс портов на роутере")
        print("   3. Или используйте ngrok для доступа из интернета")
        print("\n   Команда для ngrok:")
        print(f"   ngrok http {port}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

