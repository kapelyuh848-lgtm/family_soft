import customtkinter as ctk
import sqlite3
from datetime import datetime, timedelta
from tkinter import messagebox
from functools import partial  # <--- ВАЖНО: Это исправляет глюк с кнопками


class MembersFrame(ctk.CTkFrame):
    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)

        # --- 1. БЛОК СТАТИСТИКИ ---
        self.stats_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.stats_frame.pack(fill="x", pady=10)

        self.create_stat_card("За день", 0)
        self.create_stat_card("За неделю", 1)
        self.create_stat_card("За месяц", 2)

        self.update_stats()

        # --- 2. БЛОК УПРАВЛЕНИЯ (ДОБАВИТЬ) ---
        ctrl_frame = ctk.CTkFrame(self)
        ctrl_frame.pack(fill="x", pady=10, padx=5)

        self.nick_entry = ctk.CTkEntry(ctrl_frame, placeholder_text="Никнейм")
        self.nick_entry.pack(side="left", padx=10, pady=10)

        ctk.CTkButton(ctrl_frame, text="Добавить", fg_color="green", command=self.add_member).pack(side="left", padx=10)
        ctk.CTkButton(ctrl_frame, text="Обновить список", fg_color="gray", command=self.render_list).pack(side="right",
                                                                                                          padx=10)

        # --- 3. ЗАГОЛОВКИ СПИСКА ---
        header_frame = ctk.CTkFrame(self, height=30)
        header_frame.pack(fill="x", padx=5)

        ctk.CTkLabel(header_frame, text="Никнейм", width=200, anchor="w", font=("Arial", 12, "bold")).pack(side="left",
                                                                                                           padx=10)
        ctk.CTkLabel(header_frame, text="Ранг (1-7)", width=120, font=("Arial", 12, "bold")).pack(side="left", padx=10)
        ctk.CTkLabel(header_frame, text="Действия", width=250, font=("Arial", 12, "bold")).pack(side="left", padx=40)

        # --- 4. СПИСОК ЛЮДЕЙ (СКРОЛЛ) ---
        self.scroll_frame = ctk.CTkScrollableFrame(self)
        self.scroll_frame.pack(fill="both", expand=True, padx=5, pady=5)

        self.render_list()

    def create_stat_card(self, title, col):
        frame = ctk.CTkFrame(self.stats_frame, width=200)
        frame.grid(row=0, column=col, padx=10, sticky="ew")
        self.stats_frame.grid_columnconfigure(col, weight=1)

        ctk.CTkLabel(frame, text=title, font=("Arial", 14, "bold")).pack(pady=5)
        lbl = ctk.CTkLabel(frame, text="In: 0 | Out: 0", font=("Arial", 16))
        lbl.pack(pady=5)

        if col == 0:
            self.lbl_day = lbl
        elif col == 1:
            self.lbl_week = lbl
        elif col == 2:
            self.lbl_month = lbl

    def update_stats(self):
        conn = sqlite3.connect('family.db')
        cursor = conn.cursor()
        now = datetime.now()

        def count_stats(start_date):
            cursor.execute("SELECT event_type FROM member_history WHERE timestamp >= ?", (start_date,))
            rows = cursor.fetchall()
            joined = sum(1 for r in rows if r[0] == 'join')
            left = sum(1 for r in rows if r[0] == 'leave')
            return joined, left

        # День
        start_day = now.replace(hour=0, minute=0, second=0, microsecond=0)
        d_in, d_out = count_stats(start_day)
        self.lbl_day.configure(text=f"➕ {d_in}   ➖ {d_out}")

        # Неделя
        start_week = now - timedelta(days=7)
        w_in, w_out = count_stats(start_week)
        self.lbl_week.configure(text=f"➕ {w_in}   ➖ {w_out}")

        # Месяц
        start_month = now - timedelta(days=30)
        m_in, m_out = count_stats(start_month)
        self.lbl_month.configure(text=f"➕ {m_in}   ➖ {m_out}")
        conn.close()

    def render_list(self):
        # Очищаем старый список
        for widget in self.scroll_frame.winfo_children():
            widget.destroy()

        conn = sqlite3.connect('family.db')
        # Сортируем: Сначала по Рангу (кто выше), потом по Нику (по алфавиту)
        # Это важно, чтобы люди не прыгали хаотично
        members = conn.execute(
            "SELECT nickname, rank, has_fine FROM members ORDER BY rank DESC, nickname ASC").fetchall()
        conn.close()

        for nick, rank, has_fine in members:
            row = ctk.CTkFrame(self.scroll_frame)
            row.pack(fill="x", pady=2)

            # Настройка цвета и текста
            text_color = "#FF4444" if has_fine else "white"

            rank_display = f"{rank} ранг"
            if has_fine:
                rank_display = "⛔ ШТРАФ (1)"
                row.configure(fg_color="#3a1c1c")  # Слегка красноватый фон для штрафников

            # Ник
            ctk.CTkLabel(row, text=nick, width=200, anchor="w", text_color=text_color, font=("Arial", 14, "bold")).pack(
                side="left", padx=10)

            # Ранг
            ctk.CTkLabel(row, text=rank_display, width=120, text_color=text_color).pack(side="left", padx=10)

            # Кнопки
            btn_frame = ctk.CTkFrame(row, fg_color="transparent")
            btn_frame.pack(side="right", padx=10)

            # Используем partial, чтобы намертво привязать кнопку к нику

            # Вверх
            ctk.CTkButton(btn_frame, text="⬆", width=35, fg_color="#3B8ED0",
                          command=partial(self.change_rank, nick, 1)).pack(side="left", padx=2)

            # Вниз
            ctk.CTkButton(btn_frame, text="⬇", width=35, fg_color="#3B8ED0",
                          command=partial(self.change_rank, nick, -1)).pack(side="left", padx=2)

            # Штраф / Снять
            if has_fine:
                ctk.CTkButton(btn_frame, text="СНЯТЬ", width=60, fg_color="green", hover_color="darkgreen",
                              command=partial(self.toggle_fine, nick, 0)).pack(side="left", padx=5)
            else:
                ctk.CTkButton(btn_frame, text="ШТРАФ", width=60, fg_color="#B22222", hover_color="#800000",
                              command=partial(self.toggle_fine, nick, 1)).pack(side="left", padx=5)

            # Кик
            ctk.CTkButton(btn_frame, text="❌", width=35, fg_color="#333333", hover_color="red",
                          command=partial(self.kick_member, nick)).pack(side="left", padx=5)

    def add_member(self):
        nick = self.nick_entry.get().strip()  # Убираем лишние пробелы
        if not nick: return

        conn = sqlite3.connect('family.db')
        try:
            now = datetime.now()
            # Добавляем нового (ранг 1, штрафа нет)
            conn.execute("INSERT INTO members (nickname, rank, has_fine, date_joined) VALUES (?, 1, 0, ?)", (nick, now))
            # Пишем в историю
            conn.execute("INSERT INTO member_history (event_type, timestamp) VALUES ('join', ?)", (now,))
            conn.commit()
            self.nick_entry.delete(0, 'end')
        except sqlite3.IntegrityError:
            messagebox.showerror("Ошибка", f"Игрок {nick} уже есть в списке!")
        finally:
            conn.close()

        self.render_list()
        self.update_stats()

    def kick_member(self, nick):
        if not messagebox.askyesno("Подтверждение", f"Вы точно хотите уволить {nick}?"): return

        conn = sqlite3.connect('family.db')
        conn.execute("DELETE FROM members WHERE nickname = ?", (nick,))
        conn.execute("INSERT INTO member_history (event_type, timestamp) VALUES ('leave', ?)", (datetime.now(),))
        conn.commit()
        conn.close()

        self.render_list()
        self.update_stats()

    def change_rank(self, nick, direction):
        conn = sqlite3.connect('family.db')
        cursor = conn.cursor()

        # 1. Узнаем текущий ранг конкретного человека
        cursor.execute("SELECT rank, has_fine FROM members WHERE nickname = ?", (nick,))
        result = cursor.fetchone()

        if not result:
            conn.close()
            return

        current_rank = result[0]
        has_fine = result[1]

        # Если есть штраф, менять ранг нельзя
        if has_fine:
            messagebox.showwarning("Ошибка", "Сначала снимите штраф!")
            conn.close()
            return

        # 2. Считаем новый ранг
        new_rank = current_rank + direction

        # 3. Проверка границ (1 - 7)
        if new_rank < 1: new_rank = 1
        if new_rank > 7: new_rank = 7

        # 4. Обновляем ТОЛЬКО ЭТОГО человека
        cursor.execute("UPDATE members SET rank = ? WHERE nickname = ?", (new_rank, nick))
        conn.commit()
        conn.close()

        self.render_list()

    def toggle_fine(self, nick, set_fine):
        conn = sqlite3.connect('family.db')
        if set_fine == 1:
            # Дать штраф: ставим флаг 1 и сбрасываем ранг на 1
            conn.execute("UPDATE members SET has_fine = 1, rank = 1 WHERE nickname = ?", (nick,))
        else:
            # Снять штраф: просто убираем флаг, ранг остается 1 (надо повышать вручную)
            conn.execute("UPDATE members SET has_fine = 0 WHERE nickname = ?", (nick,))
        conn.commit()
        conn.close()

        self.render_list()