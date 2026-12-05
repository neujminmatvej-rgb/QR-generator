"""
QR-код генератор с графическим интерфейсом
Автор: Матвей Нейжмин
Версия: 2.0
"""

import qrcode
import tkinter as tk
from tkinter import ttk, messagebox, colorchooser
from PIL import Image, ImageTk
import re
import os
from datetime import datetime


# ============================================================
# КЛАСС ГЛАВНОГО ОКНА ПРИЛОЖЕНИЯ
# ============================================================
class QRGeneratorApp:
    """Главный класс приложения с графическим интерфейсом."""
    
    def __init__(self, root):
        """Инициализация окна и всех его компонентов."""
        self.root = root
        self.root.title("QR-код генератор v2.0")
        self.root.geometry("700x600")
        self.root.resizable(False, False)
        
        # Текущие настройки цветов
        self.fill_color = "black"
        self.back_color = "white"
        
        # Создаём все элементы интерфейса
        self.create_widgets()
        
        # Логируем запуск приложения
        self.log_action("Приложение запущено")
    
    def create_widgets(self):
        """Создание всех элементов окна."""
        # Заголовок
        title_label = tk.Label(
            self.root, 
            text="🔳 Генератор QR-кодов", 
            font=("Arial", 18, "bold")
        )
        title_label.pack(pady=10)
        
        # Рамка для ввода данных
        input_frame = ttk.LabelFrame(self.root, text="Ввод данных", padding=10)
        input_frame.pack(padx=20, pady=5, fill="x")
        
        # Выбор типа данных
        tk.Label(input_frame, text="Тип данных:").grid(row=0, column=0, sticky="w", pady=5)
        self.data_type = tk.StringVar(value="text")
        types = ["Текст", "Ссылка", "Email", "Телефон", "WiFi"]
        self.type_combo = ttk.Combobox(
            input_frame, 
            textvariable=self.data_type, 
            values=types, 
            state="readonly",
            width=20
        )
        self.type_combo.grid(row=0, column=1, pady=5, padx=5)
        self.type_combo.bind("<<ComboboxSelected>>", self.on_type_change)
        
        # Поле ввода
        tk.Label(input_frame, text="Данные:").grid(row=1, column=0, sticky="nw", pady=5)
        self.data_entry = tk.Text(input_frame, height=4, width=40, font=("Arial", 10))
        self.data_entry.grid(row=1, column=1, pady=5, padx=5)
        
        # Подсказка
        self.hint_label = tk.Label(
            input_frame, 
            text="Введите любой текст", 
            fg="gray", 
            font=("Arial", 9, "italic")
        )
        self.hint_label.grid(row=2, column=1, sticky="w", padx=5)
        
        # Рамка настроек внешнего вида
        style_frame = ttk.LabelFrame(self.root, text="Внешний вид", padding=10)
        style_frame.pack(padx=20, pady=5, fill="x")
        
        # Выбор цвета QR
        tk.Label(style_frame, text="Цвет QR:").grid(row=0, column=0, sticky="w", pady=5)
        self.fill_btn = tk.Button(
            style_frame, 
            text="Выбрать цвет", 
            command=self.choose_fill_color,
            width=15
        )
        self.fill_btn.grid(row=0, column=1, pady=5, padx=5)
        
        # Выбор цвета фона
        tk.Label(style_frame, text="Цвет фона:").grid(row=1, column=0, sticky="w", pady=5)
        self.back_btn = tk.Button(
            style_frame, 
            text="Выбрать цвет", 
            command=self.choose_back_color,
            width=15
        )
        self.back_btn.grid(row=1, column=1, pady=5, padx=5)
        
        # Размер QR
        tk.Label(style_frame, text="Размер (px):").grid(row=2, column=0, sticky="w", pady=5)
        self.size_var = tk.IntVar(value=10)
        self.size_scale = ttk.Scale(
            style_frame, 
            from_=5, 
            to=30, 
            variable=self.size_var, 
            orient="horizontal"
        )
        self.size_scale.grid(row=2, column=1, pady=5, padx=5, sticky="ew")
        
        # Кнопки действий
        btn_frame = tk.Frame(self.root)
        btn_frame.pack(pady=10)
        
        self.generate_btn = tk.Button(
            btn_frame, 
            text="🔍 Предпросмотр", 
            command=self.preview_qr,
            font=("Arial", 10, "bold"),
            bg="#4CAF50", 
            fg="white",
            width=15
        )
        self.generate_btn.pack(side="left", padx=5)
        
        self.save_btn = tk.Button(
            btn_frame, 
            text="💾 Сохранить", 
            command=self.save_qr,
            font=("Arial", 10, "bold"),
            bg="#2196F3", 
            fg="white",
            width=15
        )
        self.save_btn.pack(side="left", padx=5)
        
        self.clear_btn = tk.Button(
            btn_frame, 
            text="🗑 Очистить", 
            command=self.clear_all,
            font=("Arial", 10),
            width=15
        )
        self.clear_btn.pack(side="left", padx=5)
        
        # Область предпросмотра
        preview_frame = ttk.LabelFrame(self.root, text="Предпросмотр", padding=10)
        preview_frame.pack(padx=20, pady=5, fill="both", expand=True)
        
        self.preview_label = tk.Label(preview_frame, text="QR-код появится здесь", fg="gray")
        self.preview_label.pack(expand=True)
        
        # Статусная строка
        self.status_var = tk.StringVar(value="Готов к работе")
        status_bar = tk.Label(
            self.root, 
            textvariable=self.status_var, 
            bd=1, 
            relief="sunken", 
            anchor="w"
        )
        status_bar.pack(side="bottom", fill="x")
        
        # Хранилище последнего сгенерированного QR
        self.last_qr_image = None
    
    # ============================================================
    # ОБРАБОТКА ВЫБОРА ТИПА ДАННЫХ
    # ============================================================
    def on_type_change(self, event=None):
        """Обновление подсказки при смене типа данных."""
        data_type = self.data_type.get()
        hints = {
            "Текст": "Введите любой текст",
            "Ссылка": "Пример: https://example.com",
            "Email": "Пример: user@mail.com",
            "Телефон": "Пример: +79991234567",
            "WiFi": "Формат: WIFI:T:WPA;S:ИмяСети;P:Пароль;;"
        }
        self.hint_label.config(text=hints.get(data_type, ""))
        self.log_action(f"Выбран тип: {data_type}")
    
    # ============================================================
    # ВАЛИДАЦИЯ ВВОДА
    # ============================================================
    def validate_input(self, data):
        """Проверка корректности введённых данных."""
        data_type = self.data_type.get()
        
        if not data.strip():
            return False, "Поле ввода пустое!"
        
        if data_type == "Ссылка":
            # Простая проверка URL
            url_pattern = r'^https?://.+'
            if not re.match(url_pattern, data):
                return False, "Некорректная ссылка! Должна начинаться с http:// или https://"
        
        elif data_type == "Email":
            # Проверка email по шаблону
            email_pattern = r'^[\w\.-]+@[\w\.-]+\.\w+$'
            if not re.match(email_pattern, data):
                return False, "Некорректный email! Пример: user@mail.com"
        
        elif data_type == "Телефон":
            # Проверка телефона (только цифры, +, -, пробелы)
            phone_pattern = r'^[\+\d\s\-\(\)]+$'
            if not re.match(phone_pattern, data):
                return False, "Телефон должен содержать только цифры и символы +, -, (, )"
        
        return True, "OK"
    
    # ============================================================
    # ГЕНЕРАЦИЯ QR-КОДА
    # ============================================================
    def generate_qr_image(self, data):
        """Создание изображения QR-кода с текущими настройками."""
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_M,
            box_size=self.size_var.get(),
            border=4,
        )
        qr.add_data(data)
        qr.make(fit=True)
        
        # Создаём изображение с выбранными цветами
        img = qr.make_image(
            fill_color=self.fill_color, 
            back_color=self.back_color
        )
        return img
    
    # ============================================================
    # ПРЕДПРОСМОТР QR-КОДА
    # ============================================================
    def preview_qr(self):
        """Показ QR-кода в окне приложения."""
        data = self.data_entry.get("1.0", tk.END).strip()
        
        # Валидация
        is_valid, message = self.validate_input(data)
        if not is_valid:
            messagebox.showerror("Ошибка ввода", message)
            self.status_var.set("Ошибка валидации")
            return
        
        try:
            # Генерация QR
            img = self.generate_qr_image(data)
            self.last_qr_image = img
            
            # Масштабирование для предпросмотра (макс 300x300)
            preview_size = 300
            img_copy = img.copy()
            img_copy.thumbnail((preview_size, preview_size))
            
            # Конвертация в формат tkinter
            self.tk_image = ImageTk.PhotoImage(img_copy)
            self.preview_label.config(image=self.tk_image, text="")
            
            self.status_var.set(f"QR сгенерирован ({img.size[0]}x{img.size[1]} px)")
            self.log_action("Создан предпросмотр QR")
            
        except Exception as e:
            messagebox.showerror("Ошибка генерации", f"Не удалось создать QR:\n{e}")
            self.log_action(f"Ошибка: {e}")
    
    # ============================================================
    # СОХРАНЕНИЕ QR-КОДА В ФАЙЛ
    # ============================================================
    def save_qr(self):
        """Сохранение QR-кода в PNG файл."""
        if self.last_qr_image is None:
            messagebox.showwarning("Внимание", "Сначала создайте предпросмотр QR-кода!")
            return
        
        # Формируем имя файла с датой и временем
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"qr_{timestamp}.png"
        
        try:
            self.last_qr_image.save(filename)
            full_path = os.path.abspath(filename)
            messagebox.showinfo(
                "Успех!", 
                f"QR-код сохранён:\n{full_path}"
            )
            self.status_var.set(f"Сохранено: {filename}")
            self.log_action(f"Сохранён файл: {filename}")
            
        except Exception as e:
            messagebox.showerror("Ошибка сохранения", f"Не удалось сохранить:\n{e}")
            self.log_action(f"Ошибка сохранения: {e}")
    
    # ============================================================
    # ВЫБОР ЦВЕТОВ
    # ============================================================
    def choose_fill_color(self):
        """Открытие диалога выбора цвета QR-кода."""
        color = colorchooser.askcolor(title="Выберите цвет QR-кода")
        if color[1]:  # Если цвет выбран (не отменено)
            self.fill_color = color[1]
            self.fill_btn.config(bg=color[1])
            self.log_action(f"Цвет QR изменён на {color[1]}")
    
    def choose_back_color(self):
        """Открытие диалога выбора цвета фона."""
        color = colorchooser.askcolor(title="Выберите цвет фона")
        if color[1]:
            self.back_color = color[1]
            self.back_btn.config(bg=color[1])
            self.log_action(f"Цвет фона изменён на {color[1]}")
    
    # ============================================================
    # ОЧИСТКА ПОЛЕЙ
    # ============================================================
    def clear_all(self):
        """Очистка всех полей и предпросмотра."""
        self.data_entry.delete("1.0", tk.END)
        self.preview_label.config(image="", text="QR-код появится здесь")
        self.last_qr_image = None
        self.status_var.set("Готов к работе")
        self.log_action("Очистка полей")
    
    # ============================================================
    # ЛОГИРОВАНИЕ ДЕЙСТВИЙ
    # ============================================================
    def log_action(self, message):
        """Запись действия в лог-файл."""
        try:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            with open("qr_app.log", "a", encoding="utf-8") as log_file:
                log_file.write(f"[{timestamp}] {message}\n")
        except Exception:
            pass  # Если не удалось записать лог — молча продолжаем


# ============================================================
# ТОЧКА ВХОДА В ПРОГРАММУ
# ============================================================
def main():
    """Главная функция запуска приложения."""
    print("=" * 50)
    print("  QR-код генератор v2.0")
    print("  Автор: Матвей Нейжмин")
    print("=" * 50)
    
    # Создаём главное окно
    root = tk.Tk()
    
    # Создаём приложение
    app = QRGeneratorApp(root)
    
    # Запускаем главный цикл обработки событий
    root.mainloop()
    
    print("Приложение закрыто. До свидания!")


if __name__ == "__main__":
    main()