import customtkinter as ctk
import sqlite3
from datetime import datetime
from tkinter import messagebox


class GeneralFrame(ctk.CTkFrame):
    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)

        # --- БЛОК 1: СКЛАД (Сейф) ---
        ctk.CTkLabel(self, text="📦 Склад и Общак", font=("Arial", 20, "bold")).pack(pady=(10, 5))

        self.items_frame = ctk.CTkFrame(self)
        self.items_frame.pack(fill="x", padx=10, pady=5)

        # Отображение склада
        self.render_storage()

        # Управление складом
        storage_ctrl = ctk.CTkFrame(self)
        storage_ctrl.pack(fill="x", padx=10, pady=5)

        self.names_map = {
            'virt': '💰 Вирты', 'mat': '📦 Маты', 'powder': '❄️ Пудра',
            'tea': '🍃 Чай', 'ammo': '🔫 Патроны', 'medkit': '💊 Аптечки',
            'mask': '🎭 Маски', 'tie': '⛓️ Стяжки'
        }

        self.item_combo = ctk.CTkComboBox(storage_ctrl, values=list(self.names_map.values()), width=140)
        self.item_combo.pack(side="left", padx=10, pady=10)

        self.amount_entry = ctk.CTkEntry(storage_ctrl, placeholder_text="Кол-во", width=80)
        self.amount_entry.pack(side="left", padx=10)

        ctk.CTkButton(storage_ctrl, text="+", width=40, fg_color="green",
                      command=lambda: self.update_resource("add")).pack(side="left", padx=5)
        ctk.CTkButton(storage_ctrl, text="-", width=40, fg_color="#B22222",
                      command=lambda: self.update_resource("remove")).pack(side="left", padx=5)

        # --- БЛОК 2: БЫСТРОЕ УПРАВЛЕНИЕ СОСТАВОМ ---
        ctk.CTkLabel(self, text="👥 Быстрое принятие/увольнение", font=("Arial", 20, "bold")).pack(pady=(20, 5))

        people_frame = ctk.CTkFrame(self)
        people_frame.pack(fill="x", padx=10, pady=5)

        # Счетчик людей
        self.count_label = ctk.CTkLabel(people_frame, text="Всего людей: 0", font=("Arial", 16, "bold"))
        self.count_label.grid(row=0, column=0, columnspan=4, pady=5)

        # Поля ввода
        self.nick_entry = ctk.CTkEntry(people_frame, placeholder_text="Никнейм игрока", width=150)
        self.nick_entry.grid(row=1, column=0, padx=10, pady=10)

        self.reason_entry = ctk.CTkEntry(people_frame, placeholder_text="Причина", width=200)
        self.reason_entry.grid(row=1, column=1, padx=10, pady=10)

        # Кнопки
        ctk.CTkButton(people_frame, text="Принять ✅", fg_color="green", width=100,
                      command=self.add_member).grid(row=1, column=2, padx=5)

        ctk.CTkButton(people_frame, text="Уволить ❌", fg_color="#B22222", width=100,
                      command=self.remove_member).grid(row=1, column=3, padx=5)

        self.update_member_count()

        # --- БЛОК 3: ЛОГИ ---
        ctk.CTkLabel(self, text="📜 Общие логи", font=("Arial", 14)).pack(pady=(15, 0), anchor="w", padx=10)
        self.log_box = ctk.CTkTextbox(self, height=120)
        self.log_box.pack(fill="both", expand=True, padx=10, pady=5)
        self.refresh_logs()

    # --- ФУНКЦИИ СКЛАДА ---
    def render_storage(self):
        for widget in self.items_frame.winfo_children():
            widget.destroy()

        conn = sqlite3.connect('family.db')
        res = conn.execute("SELECT name, count FROM resources").fetchall()
        conn.close()

        current_data = {item[0]: item[1] for item in res}

        keys = ['virt', 'mat', 'powder', 'tea', 'ammo', 'medkit', 'mask', 'tie']
        names_ru = ['💰 Вирты', '📦 Маты', '❄️ Пудра', '🍃 Чай', '🔫 Патроны', '💊 Аптечки', '🎭 Маски', '⛓️ Стяжки']

        for i, key in enumerate(keys):
            val = current_data.get(key, 0)
            lbl = ctk.CTkLabel(self.items_frame, text=f"{names_ru[i]}\n{val}",
                               width=80, height=40, fg_color="#333333", corner_radius=5)
            lbl.grid(row=i // 4, column=i % 4, padx=5, pady=5, sticky="ew")
            self.items_frame.grid_columnconfigure(i % 4, weight=1)

    def update_resource(self, mode):
        name_display = self.item_combo.get()
        amount_str = self.amount_entry.get()
        if not amount_str.isdigit(): return

        amount = int(amount_str)
        item_key = [k for k, v in self.names_map.items() if v == name_display][0]

        conn = sqlite3.connect('family.db')
        if mode == "add":
            conn.execute("UPDATE resources SET count = count + ? WHERE name = ?", (amount, item_key))
            act = f"➕ Склад: +{amount} {name_display}"
        else:
            conn.execute("UPDATE resources SET count = count - ? WHERE name = ?", (amount, item_key))
            act = f"➖ Склад: -{amount} {name_display}"

        self.write_log(conn, act)
        conn.close()
        self.render_storage()
        self.amount_entry.delete(0, 'end')

    # --- ИСПРАВЛЕННЫЕ ФУНКЦИИ СОСТАВА ---
    def update_member_count(self):
        conn = sqlite3.connect('family.db')
        # Считаем количество записей в таблице members
        count = conn.execute("SELECT COUNT(*) FROM members").fetchone()[0]
        conn.close()
        self.count_label.configure(text=f"Всего людей в семье: {count}")

    def add_member(self):
        nick = self.nick_entry.get()
        reason = self.reason_entry.get() or "Не указана"

        if not nick:
            messagebox.showwarning("Ошибка", "Введите ник!")
            return

        conn = sqlite3.connect('family.db')
        try:
            now = datetime.now()
            # 1. Добавляем в таблицу members (с учетом ранга и штрафа по умолчанию)
            conn.execute("INSERT INTO members (nickname, rank, has_fine, date_joined) VALUES (?, 1, 0, ?)", (nick, now))

            # 2. Добавляем в историю (для статистики во вкладке Люди)
            conn.execute("INSERT INTO member_history (event_type, timestamp) VALUES ('join', ?)", (now,))

            # 3. Пишем в лог
            log_msg = f"✅ Инвайт: {nick} | Причина: {reason}"
            self.write_log(conn, log_msg)

            conn.close()
            messagebox.showinfo("Успех", f"{nick} принят в семью!")
            self.nick_entry.delete(0, 'end')
            self.reason_entry.delete(0, 'end')
            self.update_member_count()
            self.refresh_logs()

        except sqlite3.IntegrityError:
            messagebox.showerror("Ошибка", "Этот человек уже есть в базе!")
            conn.close()

    def remove_member(self):
        nick = self.nick_entry.get()
        reason = self.reason_entry.get() or "Не указана"

        if not nick:
            messagebox.showwarning("Ошибка", "Введите ник!")
            return

        conn = sqlite3.connect('family.db')
        cursor = conn.cursor()

        # Проверяем, есть ли такой игрок
        cursor.execute("SELECT * FROM members WHERE nickname = ?", (nick,))
        if cursor.fetchone() is None:
            messagebox.showerror("Ошибка", "Такого человека нет в списке!")
            conn.close()
            return

        # 1. Удаляем из таблицы members
        cursor.execute("DELETE FROM members WHERE nickname = ?", (nick,))

        # 2. Добавляем в историю (для статистики)
        now = datetime.now()
        cursor.execute("INSERT INTO member_history (event_type, timestamp) VALUES ('leave', ?)", (now,))

        # 3. Пишем в лог
        log_msg = f"❌ Кик/Уход: {nick} | Причина: {reason}"
        self.write_log(conn, log_msg)

        conn.close()
        messagebox.showinfo("Успех", f"{nick} удален из списка.")
        self.nick_entry.delete(0, 'end')
        self.reason_entry.delete(0, 'end')
        self.update_member_count()
        self.refresh_logs()

    # --- ОБЩИЕ ФУНКЦИИ ---
    def write_log(self, conn, text):
        now = datetime.now().strftime("%Y-%m-%d %H:%M")
        conn.execute("INSERT INTO logs (action, timestamp) VALUES (?, ?)", (text, now))
        conn.commit()

    def refresh_logs(self):
        conn = sqlite3.connect('family.db')
        logs = conn.execute("SELECT timestamp, action FROM logs ORDER BY id DESC LIMIT 50").fetchall()
        conn.close()

        self.log_box.configure(state="normal")
        self.log_box.delete("1.0", "end")
        for ts, action in logs:
            self.log_box.insert("end", f"[{ts}] {action}\n")
        self.log_box.configure(state="disabled")