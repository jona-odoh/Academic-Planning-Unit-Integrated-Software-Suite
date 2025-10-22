import tkinter as tk
from tkinter import ttk, messagebox
from database import get_connection


class UsersFrame(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent)
        self.build_ui()
        self.load_users()

    def build_ui(self):
        top = tk.Frame(self)
        top.pack(fill="x", pady=6)

        tk.Label(top, text="Username").grid(row=0, column=0, padx=4)
        tk.Label(top, text="Password").grid(row=0, column=1, padx=4)
        tk.Label(top, text="Role").grid(row=0, column=2, padx=4)

        self.username_entry = tk.Entry(top, width=20)
        self.password_entry = tk.Entry(top, width=20)
        self.role_cb = ttk.Combobox(
            top, values=["admin", "staff"], width=10, state="readonly")
        self.role_cb.set("staff")

        self.username_entry.grid(row=1, column=0, padx=4)
        self.password_entry.grid(row=1, column=1, padx=4)
        self.role_cb.grid(row=1, column=2, padx=4)

        tk.Button(top, text="Add User", command=self.add_user).grid(
            row=1, column=3, padx=6)
        tk.Button(top, text="Delete User", command=self.delete_user).grid(
            row=1, column=4, padx=6)

        cols = ("id", "username", "role")
        self.tree = ttk.Treeview(self, columns=cols, show="headings")
        for c in cols:
            self.tree.heading(c, text=c.title())
            self.tree.column(c, width=150)
        self.tree.pack(expand=True, fill="both", pady=8)

    def load_users(self):
        for i in self.tree.get_children():
            self.tree.delete(i)
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("SELECT id, username, role FROM users ORDER BY username")
        for r in cur.fetchall():
            self.tree.insert("", "end", values=r)
        conn.close()

    def add_user(self):
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()
        role = self.role_cb.get().strip()
        if not (username and password and role):
            messagebox.showerror("Validation", "Fill all fields.")
            return
        try:
            conn = get_connection()
            cur = conn.cursor()
            cur.execute(
                "INSERT INTO users (username, password, role) VALUES (?, ?, ?)", (username, password, role))
            conn.commit()
            conn.close()
            self.load_users()
            messagebox.showinfo("Success", "User added.")
        except Exception as e:
            messagebox.showerror("Error", f"Could not add user: {e}")

    def delete_user(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("Select", "Select a user to delete.")
            return
        user_id = self.tree.item(sel[0], "values")[0]
        if not messagebox.askyesno("Confirm", "Delete selected user?"):
            return
        try:
            conn = get_connection()
            cur = conn.cursor()
            cur.execute("DELETE FROM users WHERE id=?", (user_id,))
            conn.commit()
            conn.close()
            self.load_users()
            messagebox.showinfo("Deleted", "User deleted.")
        except Exception as e:
            messagebox.showerror("Error", f"Could not delete user: {e}")
