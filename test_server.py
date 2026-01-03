"""
Простой тест для проверки работы веб-сервера
"""
import flet as ft

def main(page: ft.Page):
    page.title = "Тест сервера"
    page.add(
        ft.Text("✅ Сервер работает!", size=30, color=ft.colors.GREEN),
        ft.Text("Если вы видите это сообщение, сервер запущен правильно.", size=16)
    )

if __name__ == "__main__":
    port = 1234
    print(f"Запуск тестового сервера на http://localhost:{port}")
    ft.app(
        target=main,
        view=ft.AppView.WEB_BROWSER,
        port=port,
        host="0.0.0.0"
    )

