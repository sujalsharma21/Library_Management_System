
import customtkinter as ctk
from app import LMSApp

# ── Global theme settings ──────────────────────────────────────────────────────
ctk.set_appearance_mode("dark")          # "dark" | "light" | "system"
ctk.set_default_color_theme("blue")      # "blue" | "green" | "dark-blue"

if __name__ == "__main__":
    app = LMSApp()
    app.mainloop()
