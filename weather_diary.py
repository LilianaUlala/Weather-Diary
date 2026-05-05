import tkinter as tk
from tkinter import ttk, messagebox
import json
import os
from datetime import datetime

DATA_FILE = "data/weather_data.json"

class WeatherDiaryApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Weather Diary")
        self.records = []
        self.load_data()

        # --- Интерфейс ---
        ttk.Label(root, text="Дата (ГГГГ-ММ-ДД):").grid(row=0, column=0, padx=5, pady=5)
        self.date_entry = ttk.Entry(root)
        self.date_entry.grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(root, text="Температура:").grid(row=1, column=0, padx=5, pady=5)
        self.temp_entry = ttk.Entry(root)
        self.temp_entry.grid(row=1, column=1, padx=5, pady=5)

        ttk.Label(root, text="Описание:").grid(row=2, column=0, padx=5, pady=5)
        self.desc_entry = ttk.Entry(root)
        self.desc_entry.grid(row=2, column=1, padx=5, pady=5)

        ttk.Label(root, text="Осадки:").grid(row=3, column=0, padx=5, pady=5)
        self.precip_var = tk.StringVar(value="Нет")
        ttk.Radiobutton(root, text="Да", variable=self.precip_var, value="Да").grid(row=3, column=1, sticky="w")
        ttk.Radiobutton(root, text="Нет", variable=self.precip_var, value="Нет").grid(row=3, column=1)

        ttk.Button(root, text="Добавить запись", command=self.add_record).grid(row=4, column=0, columnspan=2, pady=10)

        # Фильтры
        ttk.Label(root, text="Фильтр по дате:").grid(row=5, column=0, padx=5, pady=5)
        self.filter_date = ttk.Entry(root)
        self.filter_date.grid(row=5, column=1, padx=5, pady=5)

        ttk.Label(root, text="Фильтр по температуре (>):").grid(row=6, column=0, padx=5, pady=5)
        self.filter_temp = ttk.Entry(root)
        self.filter_temp.grid(row=6, column=1, padx=5, pady=5)

        ttk.Button(root, text="Применить фильтр", command=self.apply_filter).grid(row=7, column=0, columnspan=2, pady=10)

        # Таблица записей
        self.tree = ttk.Treeview(root, columns=("date", "temp", "desc", "precip"), show="headings")
        self.tree.heading("date", text="Дата")
        self.tree.heading("temp", text="Температура")
        self.tree.heading("desc", text="Описание")
        self.tree.heading("precip", text="Осадки")
        self.tree.grid(row=8, column=0, columnspan=2, padx=5, pady=5)

    def add_record(self):
        date = self.date_entry.get()
        temp = self.temp_entry.get()
        desc = self.desc_entry.get()
        precip = self.precip_var.get()

        # Валидация
        try:
            datetime.strptime(date, "%Y-%m-%d")
            temp = float(temp)
            if not desc:
                raise ValueError("Описание не может быть пустым")
        except ValueError as e:
            messagebox.showerror("Ошибка", str(e))
            return

        record = {"date": date, "temp": temp, "desc": desc, "precip": precip}
        self.records.append(record)
        self.update_table()
        self.save_data()

    def update_table(self):
        for i in self.tree.get_children():
            self.tree.delete(i)
        for rec in self.records:
            self.tree.insert("", "end", values=(rec["date"], rec["temp"], rec["desc"], rec["precip"]))

    def apply_filter(self):
        filter_date = self.filter_date.get()
        filter_temp = self.filter_temp.get()

        filtered = self.records[:]

        if filter_date:
            try:
                datetime.strptime(filter_date, "%Y-%m-%d")
                filtered = [r for r in filtered if r["date"] == filter_date]
            except ValueError:
                messagebox.showerror("Ошибка", "Неверный формат даты для фильтра")
                return

        if filter_temp:
            try:
                temp_val = float(filter_temp)
                filtered = [r for r in filtered if r["temp"] > temp_val]
            except ValueError:
                messagebox.showerror("Ошибка", "Температура фильтра должна быть числом")
                return

        self.update_table(filtered)

    def save_data(self):
        os.makedirs(os.path.dirname(DATA_FILE), exist_ok=True)
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(self.records, f, ensure_ascii=False, indent=4)

    def load_data(self):
        if os.path.exists(DATA_FILE):
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                self.records = json.load(f)

if __name__ == "__main__":
    root = tk.Tk()
    app = WeatherDiaryApp(root)
    root.mainloop()