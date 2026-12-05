import qrcode

def generate_qr(data: str, filename: str = "qr.png"):
    """Генерирует QR-код и сохраняет в файл."""
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=10,
        border=4,
    )
    qr.add_data(data)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")
    img.save(filename)
    print(f"QR-код сохранён: {filename}")

if __name__ == "__main__":
    print("=== Генератор QR-кодов ===")
    text = input("Введите текст или ссылку: ")
    name = input("Имя файла (по умолчанию qr.png): ") or "qr.png"
    generate_qr(text, name)