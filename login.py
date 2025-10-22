import ttkbootstrap as ttk
from ttkbootstrap.constants import *
import sqlite3


class LoginFrame(ttk.Frame):
    def __init__(self, parent, on_success):
        super().__init__(parent, padding=40)
        self.on_success = on_success

        # Title
        ttk.Label(self, text="Academic Planning System",
                  font=("Segoe UI", 18, "bold")).pack(pady=20)

        # Username
        ttk.Label(self, text="Username:", font=(
            "Segoe UI", 12)).pack(anchor="w")
        self.username_entry = ttk.Entry(self, width=30)
        self.username_entry.pack(pady=5)

        # Password
        ttk.Label(self, text="Password:", font=(
            "Segoe UI", 12)).pack(anchor="w")
        self.password_entry = ttk.Entry(self, width=30, show="*")
        self.password_entry.pack(pady=5)

        # Login Button
        ttk.Button(self, text="Login", bootstyle=PRIMARY,
                   command=self.login).pack(pady=15)

        self.status_label = ttk.Label(self, text="", bootstyle=DANGER)
        self.status_label.pack()

    def login(self):
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()

        conn = sqlite3.connect("acadplan.db")
        cur = conn.cursor()
        cur.execute(
            "SELECT role FROM users WHERE username=? AND password=?", (username, password))
        row = cur.fetchone()
        conn.close()

        if row:
            self.on_success(username, row[0])
        else:
            self.status_label.config(text="Invalid credentials")
