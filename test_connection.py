"""
Тест подключения к серверу
Проверяет, доступен ли сервер на указанном адресе
"""
import socket
import sys

def test_connection(host, port):
    """Проверяет доступность порта"""
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(3)
        result = sock.connect_ex((host, port))
        sock.close()
        return result == 0
    except Exception as e:
        print(f"Ошибка при проверке: {e}")
        return False

if __name__ == "__main__":
    port = 1234
    
    print("=" * 50)
    print("Проверка доступности сервера")
    print("=" * 50)
    
    # Проверяем localhost
    print(f"\nПроверка localhost:{port}...")
    if test_connection("127.0.0.1", port):
        print("✅ localhost:1234 - ДОСТУПЕН")
    else:
        print("❌ localhost:1234 - НЕ ДОСТУПЕН (сервер не запущен?)")
    
    # Получаем локальный IP
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        local_ip = s.getsockname()[0]
        s.close()
        
        print(f"\nПроверка {local_ip}:{port}...")
        if test_connection(local_ip, port):
            print(f"✅ {local_ip}:{port} - ДОСТУПЕН")
        else:
            print(f"❌ {local_ip}:{port} - НЕ ДОСТУПЕН")
            print("\nВозможные причины:")
            print("  1. Сервер не запущен")
            print("  2. Файрвол блокирует подключение")
            print("  3. Сервер запущен только на localhost (127.0.0.1)")
    except Exception as e:
        print(f"Ошибка получения IP: {e}")
    
    print("\n" + "=" * 50)

