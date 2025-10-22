# exams.py
import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from tkinter import messagebox
from database import get_connection


class ExamsFrame(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent, padding=10)
        self.build_ui()
        self.load_courses()
        self.load_exams()

    def build_ui(self):
        ttk.Label(self, text="Exam Schedule", font=(
            "Segoe UI", 16, "bold")).pack(anchor="w", pady=(0, 8))

        form = ttk.Frame(self)
        form.pack(fill="x", pady=6)

        ttk.Label(form, text="Course:", width=8).grid(
            row=0, column=0, padx=4, sticky="w")
        self.course_cb = ttk.Combobox(form, width=50, state="readonly")
        self.course_cb.grid(row=0, column=1, padx=4)

        ttk.Label(form, text="Date (YYYY-MM-DD):",
                  width=20).grid(row=1, column=0, padx=4, sticky="w")
        self.date = ttk.Entry(form, width=20)
        self.date.grid(row=1, column=1, padx=4, sticky="w")

        ttk.Label(form, text="Time (HH:MM):", width=12).grid(
            row=2, column=0, padx=4, sticky="w")
        self.time = ttk.Entry(form, width=20)
        self.time.grid(row=2, column=1, padx=4, sticky="w")

        ttk.Label(form, text="Venue:", width=8).grid(
            row=3, column=0, padx=4, sticky="w")
        self.venue = ttk.Entry(form, width=30)
        self.venue.grid(row=3, column=1, padx=4, sticky="w")

        btns = ttk.Frame(self)
        btns.pack(fill="x", pady=6)
        ttk.Button(btns, text="Schedule Exam", bootstyle=SUCCESS,
                   command=self.add_exam).pack(side="left", padx=4)
        ttk.Button(btns, text="Delete Exam", bootstyle=DANGER,
                   command=self.delete_exam).pack(side="left", padx=4)

        self.tree = ttk.Treeview(self, columns=(
            "id", "course", "date", "time", "venue"), show="headings", height=14)
        for col in ("id", "course", "date", "time", "venue"):
            self.tree.heading(col, text=col.title())
        self.tree.column("id", width=60, anchor="center")
        self.tree.column("course", width=380)
        self.tree.column("date", width=120, anchor="center")
        self.tree.column("time", width=100, anchor="center")
        self.tree.column("venue", width=150, anchor="w")
        self.tree.pack(expand=True, fill="both")
        self.tree.bind("<<TreeviewSelect>>", self.on_select)

    def load_courses(self):
        conn = get_connection()
        cur = conn.cursor()
        cur.execute(
            "SELECT course_code || ' - ' || course_title FROM courses ORDER BY course_code")
        self.course_cb["values"] = [r[0] for r in cur.fetchall()]
        conn.close()

    def load_exams(self):
        for r in self.tree.get_children():
            self.tree.delete(r)
        conn = get_connection()
        cur = conn.cursor()
        cur.execute(
            "SELECT id, course_code || ' - ' || course_title as course, date, time, venue FROM exam_schedule ORDER BY date")
        for row in cur.fetchall():
            self.tree.insert("", "end", values=row)
        conn.close()

    def add_exam(self):
        course = self.course_cb.get().strip()
        date = self.date.get().strip()
        time = self.time.get().strip()
        venue = self.venue.get().strip()
        if not (course and date and time and venue):
            messagebox.showerror("Validation", "Fill all fields.")
            return
        code, title = course.split(
            " - ", 1) if " - " in course else (course, "")
        try:
            conn = get_connection()
            cur = conn.cursor()
            cur.execute(
                "SELECT id FROM exam_schedule WHERE course_code=? AND date=?", (code.strip(), date))
            if cur.fetchone():
                messagebox.showerror(
                    "Duplicate", "Exam for this course on this date already exists.")
                conn.close()
                return
            cur.execute("INSERT INTO exam_schedule (course_code, course_title, date, time, venue) VALUES (?, ?, ?, ?, ?)",
                        (code.strip(), title.strip(), date, time, venue))
            conn.commit()
            conn.close()
            self.load_exams()
            messagebox.showinfo("Success", "Exam scheduled.")
            self.clear_form()
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def on_select(self, _):
        sel = self.tree.selection()
        if not sel:
            return
        _, course, date, time, venue = self.tree.item(sel[0], "values")
        self.course_cb.set(course)
        self.date.delete(0, "end")
        self.date.insert(0, date)
        self.time.delete(0, "end")
        self.time.insert(0, time)
        self.venue.delete(0, "end")
        self.venue.insert(0, venue)

    def delete_exam(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("Select", "Select an exam first.")
            return
        exam_id = self.tree.item(sel[0], "values")[0]
        if not messagebox.askyesno("Confirm", "Delete selected exam?"):
            return
        try:
            conn = get_connection()
            cur = conn.cursor()
            cur.execute("DELETE FROM exam_schedule WHERE id=?", (exam_id,))
            conn.commit()
            conn.close()
            self.load_exams()
            messagebox.showinfo("Deleted", "Exam removed.")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def clear_form(self):
        self.course_cb.set("")
        self.date.delete(0, "end")
        self.time.delete(0, "end")
        self.venue.delete(0, "end")
