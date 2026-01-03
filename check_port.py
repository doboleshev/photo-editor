"""
Проверка доступности порта 8080
"""
import socket

def check_port(port=8080):
    """Проверяет, свободен ли порт"""
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    result = sock.connect_ex(('127.0.0.1', port))
    sock.close()
    return result == 0

if __name__ == "__main__":
    port = 1234
    print(f"Проверка порта {port}...")
    
    if check_port(port):
        print(f"❌ Порт {port} ЗАНЯТ!")
        print("\nЧтобы узнать, какой процесс использует порт:")
        print(f"  Windows: netstat -ano | findstr :{port}")
        print(f"  Linux/Mac: lsof -i :{port}")
    else:
        print(f"✅ Порт {port} СВОБОДЕН")
        print("Можно запускать сервер!")

