# Быстрый старт - Решение проблемы "Could not connected to Flet server"

Если вы получаете ошибку "Could not connected to Flet server in 30 seconds", попробуйте варианты запуска в следующем порядке:

## Вариант 1: Самый простой (рекомендуется первым!)

```bash
python web_server_fixed.py
```

Этот вариант использует минимальные настройки - без указания host и view, что часто решает проблему подключения.

## Вариант 1b: Простой запуск

```bash
python web_server_simple.py
```

Этот вариант использует переменные окружения и `FLET_APP` view.

## Вариант 2: Локальный запуск

```bash
python web_server_local.py
```

Использует `host="127.0.0.1"` вместо `"0.0.0.0"`, что может решить проблемы с подключением. 
**Ограничение**: доступен только с этого компьютера.

## Вариант 3: Через переменные окружения

```bash
# Windows PowerShell
$env:FLET_SERVER_PORT = "1234"
$env:FLET_SERVER_IP = "0.0.0.0"
python main.py
```

```bash
# Windows CMD
set FLET_SERVER_PORT=1234
set FLET_SERVER_IP=0.0.0.0
python main.py
```

```bash
# Linux/Mac
export FLET_SERVER_PORT=1234
export FLET_SERVER_IP=0.0.0.0
python main.py
```

## Вариант 4: Обновление Flet

Если ничего не помогает, попробуйте обновить Flet:

```bash
pip install --upgrade flet
```

Затем попробуйте снова:
```bash
python web_server_simple.py
```

## Проверка работы

После запуска любого варианта:
1. Подождите 5-10 секунд
2. Откройте браузер вручную: `http://localhost:1234`
3. Если страница открывается - сервер работает!

## Если ничего не помогает

1. Проверьте версию Python: `python --version` (должна быть >= 3.8)
2. Проверьте версию Flet: `pip show flet`
3. Переустановите зависимости: `pip install --upgrade -r requirements.txt`
4. Попробуйте другой порт (измените `port = 1234` на другой, например `5000`)

