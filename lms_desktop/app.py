
import customtkinter as ctk
from tkinter import messagebox
from werkzeug.security import check_password_hash
from db import get_connection, test_connection


class LMSApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Library Management System")
        self.geometry("500x600")
        self.resizable(False, False)

        # Centre on screen
        self.update_idletasks()
        x = (self.winfo_screenwidth()  // 2) - 250
        y = (self.winfo_screenheight() // 2) - 300
        self.geometry(f"500x600+{x}+{y}")

        # Current logged-in user info
        self.current_user = None

        self._build_login()

    # ── Login Screen ───────────────────────────────────────────────────────────

    def _build_login(self):
        """Draw the login form."""
        self._clear()
        self.geometry("500x600")
        self.resizable(False, False)

        # Header
        ctk.CTkLabel(self, text="📚", font=("Arial", 60)).pack(pady=(60, 5))
        ctk.CTkLabel(self, text="Library Management System",
                     font=ctk.CTkFont(size=22, weight="bold")).pack()
        ctk.CTkLabel(self, text="Sign in to continue",
                     font=ctk.CTkFont(size=13),
                     text_color="gray").pack(pady=(4, 30))

        # Form frame
        frame = ctk.CTkFrame(self, corner_radius=12)
        frame.pack(padx=60, fill="x")

        ctk.CTkLabel(frame, text="Username",
                     font=ctk.CTkFont(size=13, weight="bold"),
                     anchor="w").pack(padx=20, pady=(20, 4), fill="x")
        self.username_entry = ctk.CTkEntry(frame, placeholder_text="Enter username",
                                           height=40, corner_radius=8)
        self.username_entry.pack(padx=20, fill="x")

        ctk.CTkLabel(frame, text="Password",
                     font=ctk.CTkFont(size=13, weight="bold"),
                     anchor="w").pack(padx=20, pady=(14, 4), fill="x")
        self.password_entry = ctk.CTkEntry(frame, placeholder_text="Enter password",
                                           show="•", height=40, corner_radius=8)
        self.password_entry.pack(padx=20, fill="x")
        self.password_entry.bind("<Return>", lambda e: self._do_login())

        # Show/hide password
        self.show_pwd = False
        ctk.CTkButton(frame, text="Show Password", height=28,
                      fg_color="transparent", text_color="gray",
                      hover_color=("gray85", "gray25"),
                      font=ctk.CTkFont(size=11),
                      command=self._toggle_password).pack(pady=(4, 0))

        ctk.CTkButton(frame, text="Login", height=44, corner_radius=8,
                      font=ctk.CTkFont(size=14, weight="bold"),
                      command=self._do_login).pack(padx=20, pady=20, fill="x")

        # Status label
        self.login_status = ctk.CTkLabel(self, text="", text_color="#e74c3c",
                                         font=ctk.CTkFont(size=12))
        self.login_status.pack(pady=8)

        # DB connection indicator
        status = "🟢 Database connected" if test_connection() else "🔴 Database not connected — check db.py"
        ctk.CTkLabel(self, text=status,
                     font=ctk.CTkFont(size=11),
                     text_color="gray").pack(side="bottom", pady=12)

        self.username_entry.focus()

    def _toggle_password(self):
        self.show_pwd = not self.show_pwd
        self.password_entry.configure(show="" if self.show_pwd else "•")

    def _do_login(self):
        username = self.username_entry.get().strip()
        password = self.password_entry.get()

        if not username or not password:
            self.login_status.configure(text="Username and password are required.")
            return

        try:
            conn = get_connection()
            with conn.cursor() as cur:
                cur.execute("SELECT * FROM users WHERE username = %s", (username,))
                user = cur.fetchone()
            conn.close()
        except Exception as e:
            self.login_status.configure(text=f"DB Error: {e}")
            return

        if user and check_password_hash(user["password"], password):
            self.current_user = user
            self._open_dashboard()
        else:
            self.login_status.configure(text="Invalid username or password.")
            self.password_entry.delete(0, "end")

    # ── Dashboard ──────────────────────────────────────────────────────────────

    def _open_dashboard(self):
        """Switch to the main dashboard window."""
        from dashboard import DashboardWindow
        self._clear()
        self.geometry("1200x750")
        self.resizable(True, True)

        # Centre again for larger window
        self.update_idletasks()
        x = (self.winfo_screenwidth()  // 2) - 600
        y = (self.winfo_screenheight() // 2) - 375
        self.geometry(f"1200x750+{x}+{y}")

        DashboardWindow(self, self.current_user)

    def logout(self):
        """Return to login screen."""
        self.current_user = None
        self._build_login()
        self.geometry("500x600")
        self.resizable(False, False)

    # ── Helper ─────────────────────────────────────────────────────────────────

    def _clear(self):
        """Destroy all widgets in the window."""
        for widget in self.winfo_children():
            widget.destroy()
