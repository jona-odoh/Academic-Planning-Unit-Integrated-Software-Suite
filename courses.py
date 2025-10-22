# courses.py
import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from tkinter import messagebox
from database import get_connection


class CoursesFrame(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent, padding=10)
        self.build_ui()
        self.load_courses()

    def build_ui(self):
        header = ttk.Label(self, text="Courses", font=("Segoe UI", 16, "bold"))
        header.pack(anchor="w", pady=(0, 8))

        form = ttk.Frame(self)
        form.pack(fill="x", pady=6)

        ttk.Label(form, text="Code:", width=8).grid(
            row=0, column=0, sticky="w", padx=4)
        self.code = ttk.Entry(form, width=18)
        self.code.grid(row=0, column=1, padx=4)

        ttk.Label(form, text="Title:", width=8).grid(
            row=0, column=2, sticky="w", padx=4)
        self.title = ttk.Entry(form, width=46)
        self.title.grid(row=0, column=3, padx=4)

        ttk.Label(form, text="Unit:", width=6).grid(
            row=0, column=4, sticky="w", padx=4)
        self.unit = ttk.Entry(form, width=6)
        self.unit.grid(row=0, column=5, padx=4)

        btn_frame = ttk.Frame(self)
        btn_frame.pack(fill="x", pady=6)
        ttk.Button(btn_frame, text="Add Course", bootstyle=SUCCESS,
                   command=self.add_course).pack(side="left", padx=4)
        ttk.Button(btn_frame, text="Update Course", bootstyle=PRIMARY,
                   command=self.update_course).pack(side="left", padx=4)
        ttk.Button(btn_frame, text="Delete Course", bootstyle=DANGER,
                   command=self.delete_course).pack(side="left", padx=4)

        # Treeview
        self.tree = ttk.Treeview(self, columns=(
            "id", "code", "title", "unit"), show="headings", height=14)
        self.tree.heading("id", text="ID")
        self.tree.heading("code", text="Code")
        self.tree.heading("title", text="Title")
        self.tree.heading("unit", text="Unit")
        self.tree.column("id", width=50, anchor="center")
        self.tree.column("code", width=120, anchor="center")
        self.tree.column("title", width=500)
        self.tree.column("unit", width=60, anchor="center")
        self.tree.pack(expand=True, fill="both")
        self.tree.bind("<<TreeviewSelect>>", self.on_select)

    def load_courses(self):
        for r in self.tree.get_children():
            self.tree.delete(r)
        conn = get_connection()
        cur = conn.cursor()
        cur.execute(
            "SELECT id, course_code, course_title, unit FROM courses ORDER BY course_code")
        rows = cur.fetchall()
        conn.close()
        for row in rows:
            self.tree.insert("", "end", values=row)

    def add_course(self):
        code = self.code.get().strip()
        title = self.title.get().strip()
        unit = self.unit.get().strip()
        if not (code and title and unit.isdigit()):
            messagebox.showerror(
                "Validation", "Enter valid code, title and numeric unit.")
            return
        try:
            conn = get_connection()
            cur = conn.cursor()
            cur.execute("INSERT INTO courses (course_code, course_title, unit) VALUES (?, ?, ?)",
                        (code, title, int(unit)))
            conn.commit()
            conn.close()
            self.load_courses()
            messagebox.showinfo("Success", "Course added.")
            self.clear_form()
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def on_select(self, _evt):
        sel = self.tree.selection()
        if not sel:
            return
        vals = self.tree.item(sel[0], "values")
        _, code, title, unit = vals
        self.code.delete(0, "end")
        self.code.insert(0, code)
        self.title.delete(0, "end")
        self.title.insert(0, title)
        self.unit.delete(0, "end")
        self.unit.insert(0, unit)

    def update_course(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("Select", "Select a course first.")
            return
        course_id = self.tree.item(sel[0], "values")[0]
        code = self.code.get().strip()
        title = self.title.get().strip()
        unit = self.unit.get().strip()
        if not (code and title and unit.isdigit()):
            messagebox.showerror(
                "Validation", "Enter valid code, title and numeric unit.")
            return
        try:
            conn = get_connection()
            cur = conn.cursor()
            cur.execute("UPDATE courses SET course_code=?, course_title=?, unit=? WHERE id=?",
                        (code, title, int(unit), course_id))
            conn.commit()
            conn.close()
            self.load_courses()
            messagebox.showinfo("Success", "Course updated.")
            self.clear_form()
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def delete_course(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("Select", "Select a course first.")
            return
        course_id = self.tree.item(sel[0], "values")[0]
        if not messagebox.askyesno("Confirm", "Delete selected course?"):
            return
        try:
            conn = get_connection()
            cur = conn.cursor()
            cur.execute("DELETE FROM courses WHERE id=?", (course_id,))
            conn.commit()
            conn.close()
            self.load_courses()
            messagebox.showinfo("Deleted", "Course removed.")
            self.clear_form()
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def clear_form(self):
        self.code.delete(0, "end")
        self.title.delete(0, "end")
        self.unit.delete(0, "end")
