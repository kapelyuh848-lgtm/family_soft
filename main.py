import customtkinter as ctk
from tkinter import messagebox
import sqlite3
from datetime import datetime

# Импорты
from lider.lider import LeaderFrame
from silider.solider import DeputyFrame
from everyone.everyone import GeneralFrame
# Импортируем новую вкладку (создадим этот файл ниже)
from members_tab import MembersFrame


class FamilyApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.init_db()
        self.login_screen()

    def init_db(self):
        conn = sqlite3.connect('family.db')
        cursor = conn.cursor()

        # 1. Ресурсы
        cursor.execute('''CREATE TABLE IF NOT EXISTS resources
                          (
                              name
                              TEXT
                              PRIMARY
                              KEY,
                              count
                              INTEGER
                          )''')

        # 2. Логи
        cursor.execute('''CREATE TABLE IF NOT EXISTS logs
                          (
                              id
                              INTEGER
                              PRIMARY
                              KEY
                              AUTOINCREMENT,
                              action
                              TEXT,
                              timestamp
                              DATETIME
                          )''')

        # 3. Участники (обновленная структура)
        # has_fine: 0 - нет штрафа, 1 - есть штраф
        cursor.execute('''CREATE TABLE IF NOT EXISTS members
                          (
                              nickname
                              TEXT
                              PRIMARY
                              KEY,
                              rank
                              INTEGER
                              DEFAULT
                              1,
                              has_fine
                              INTEGER
                              DEFAULT
                              0,
                              date_joined
                              DATETIME
                          )''')

        # 4. История входов/выходов (для статистики)
        # event_type: 'join' или 'leave'
        cursor.execute('''CREATE TABLE IF NOT EXISTS member_history
                          (
                              id
                              INTEGER
                              PRIMARY
                              KEY
                              AUTOINCREMENT,
                              event_type
                              TEXT,
                              timestamp
                              DATETIME
                          )''')

        # Заполнение ресурсов
        base_items = [('virt', 0), ('mat', 0), ('powder', 0), ('tea', 0),
                      ('ammo', 0), ('medkit', 0), ('mask', 0), ('tie', 0)]
        for item, count in base_items:
            cursor.execute("INSERT OR IGNORE INTO resources (name, count) VALUES (?, ?)", (item, count))

        conn.commit()
        conn.close()

    def login_screen(self):
        for widget in self.winfo_children():
            widget.destroy()
        self.title("Вход")
        self.geometry("300x250")
        ctk.CTkLabel(self, text="RR Family System", font=("Arial", 18, "bold")).pack(pady=20)
        self.pass_entry = ctk.CTkEntry(self, show="*", placeholder_text="Пароль")
        self.pass_entry.pack(pady=10)
        ctk.CTkButton(self, text="Войти", command=self.check_pass).pack(pady=10)

    def check_pass(self):
        if self.pass_entry.get() == "1787":
            self.main_interface()
        else:
            messagebox.showerror("Ошибка", "Пароль неверный")

    def main_interface(self):
        for widget in self.winfo_children():
            widget.destroy()
        self.title("RR Family Tool")
        self.geometry("1100x700")

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Сайдбар
        self.sidebar = ctk.CTkFrame(self, width=160, corner_radius=0)
        self.sidebar.grid(row=0, column=0, sticky="nsew")

        ctk.CTkLabel(self.sidebar, text="МЕНЮ", font=("Arial", 20, "bold")).pack(pady=20)

        ctk.CTkButton(self.sidebar, text="Лидер", command=lambda: self.show_frame("leader")).pack(pady=10, padx=10)
        ctk.CTkButton(self.sidebar, text="Зам.Лидера", command=lambda: self.show_frame("deputy")).pack(pady=10, padx=10)
        ctk.CTkButton(self.sidebar, text="Общее (Склад)", command=lambda: self.show_frame("general")).pack(pady=10,
                                                                                                           padx=10)
        # Новая кнопка
        ctk.CTkButton(self.sidebar, text="Люди (Состав)", fg_color="#E59400", hover_color="#B87700",
                      command=lambda: self.show_frame("members")).pack(pady=10, padx=10)

        self.container = ctk.CTkFrame(self)
        self.container.grid(row=0, column=1, sticky="nsew", padx=20, pady=20)
        self.show_frame("general")

    def show_frame(self, page):
        for widget in self.container.winfo_children():
            widget.destroy()

        if page == "leader":
            LeaderFrame(self.container).pack(fill="both", expand=True)
        elif page == "deputy":
            DeputyFrame(self.container).pack(fill="both", expand=True)
        elif page == "general":
            GeneralFrame(self.container).pack(fill="both", expand=True)
        elif page == "members":
            MembersFrame(self.container).pack(fill="both", expand=True)


if __name__ == "__main__":
    app = FamilyApp()
    app.mainloop()