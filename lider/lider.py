import customtkinter as ctk

class LeaderFrame(ctk.CTkFrame):
    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)
        ctk.CTkLabel(self, text="Панель Владельца (RR)", font=("Arial", 20)).pack(pady=20)
        # Тут будут кнопки управления замами и удаления из фамы