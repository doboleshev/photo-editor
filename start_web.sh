#!/bin/bash
echo "Запуск фоторедактора в веб-режиме..."
echo ""
echo "Приложение будет доступно по адресу:"
echo "  - Локально: http://localhost:1234"
echo "  - Из сети: http://ВАШ_IP:1234"
echo ""
echo "Для остановки нажмите Ctrl+C"
echo ""
python3 web_server.py

