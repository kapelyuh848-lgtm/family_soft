import customtkinter as ctk

class DeputyFrame(ctk.CTkFrame):
    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)
        ctk.CTkLabel(self, text="Панель Заместителя", font=("Arial", 20)).pack(pady=20)
        # Тут кнопки принятия, выдачи выговоров и т.д.