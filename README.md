# QR Generator 📱

Простое консольное приложение на Python для генерации QR-кодов.

## Установка
```bash
python -m pip install -r requirements.txt
```

## Запуск
```bash
python main.py
```

## Возможности
- Генерация QR из любого текста или ссылки
- Настройка размера и уровня коррекции ошибок
- Сохранение в PNG

## Настройки генерации

Вы можете легко изменить внешний вид, размер и надежность QR-кода, отредактировав параметры в файле `main.py` (блок `qrcode.QRCode`):

```python
qr = qrcode.QRCode(
    version=1,
    error_correction=qrcode.constants.ERROR_CORRECT_M,
    box_size=10,
    border=4,
)