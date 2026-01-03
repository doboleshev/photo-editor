# Скрипт для настройки файрвола Windows
# Запустите от имени администратора: PowerShell -ExecutionPolicy Bypass -File setup_firewall.ps1

Write-Host "Настройка файрвола для фоторедактора..." -ForegroundColor Green

# Добавляем правило для порта 1234
New-NetFirewallRule -DisplayName "Photo Editor Port 1234" `
    -Direction Inbound `
    -LocalPort 1234 `
    -Protocol TCP `
    -Action Allow `
    -ErrorAction SilentlyContinue

if ($?) {
    Write-Host "✅ Правило файрвола добавлено для порта 1234" -ForegroundColor Green
} else {
    Write-Host "⚠️  Правило уже существует или произошла ошибка" -ForegroundColor Yellow
}

Write-Host "`nПроверка правил файрвола:" -ForegroundColor Cyan
Get-NetFirewallRule -DisplayName "Photo Editor*" | Format-Table DisplayName, Enabled, Direction, Action

