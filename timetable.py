# timetable.py
import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from tkinter import messagebox
from database import get_connection

DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat"]


class TimetableFrame(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent, padding=10)
        self.build_ui()
        self.load_courses()
        self.load_timetable()

    def build_ui(self):
        header = ttk.Label(self, text="Timetable",
                           font=("Segoe UI", 16, "bold"))
        header.pack(anchor="w", pady=(0, 8))

        form = ttk.Frame(self)
        form.pack(fill="x", pady=6)

        ttk.Label(form, text="Course:", width=8).grid(
            row=0, column=0, padx=4, sticky="w")
        self.course_cb = ttk.Combobox(form, width=48, state="readonly")
        self.course_cb.grid(row=0, column=1, padx=4)

        ttk.Label(form, text="Day:", width=6).grid(
            row=0, column=2, padx=4, sticky="w")
        self.day_cb = ttk.Combobox(
            form, values=DAYS, width=8, state="readonly")
        self.day_cb.grid(row=0, column=3, padx=4)

        ttk.Label(form, text="Start:", width=6).grid(
            row=1, column=0, padx=4, sticky="w")
        self.start = ttk.Entry(form, width=12)
        self.start.grid(row=1, column=1, padx=4, sticky="w")

        ttk.Label(form, text="End:", width=6).grid(
            row=1, column=2, padx=4, sticky="w")
        self.end = ttk.Entry(form, width=12)
        self.end.grid(row=1, column=3, padx=4, sticky="w")

        ttk.Label(form, text="Venue:", width=6).grid(
            row=2, column=0, padx=4, sticky="w")
        self.venue = ttk.Entry(form, width=20)
        self.venue.grid(row=2, column=1, padx=4, sticky="w")

        btns = ttk.Frame(self)
        btns.pack(fill="x", pady=6)
        ttk.Button(btns, text="Add Slot", bootstyle=SUCCESS,
                   command=self.add_slot).pack(side="left", padx=4)
        ttk.Button(btns, text="Delete Slot", bootstyle=DANGER,
                   command=self.delete_slot).pack(side="left", padx=4)
        ttk.Button(btns, text="Refresh Courses", bootstyle=SECONDARY,
                   command=self.load_courses).pack(side="left", padx=4)

        # Treeview
        self.tree = ttk.Treeview(self, columns=(
            "id", "course", "day", "start", "end", "venue"), show="headings", height=14)
        for col in ("id", "course", "day", "start", "end", "venue"):
            self.tree.heading(col, text=col.title())
        self.tree.column("id", width=50, anchor="center")
        self.tree.column("course", width=360)
        self.tree.column("day", width=80, anchor="center")
        self.tree.column("start", width=90, anchor="center")
        self.tree.column("end", width=90, anchor="center")
        self.tree.column("venue", width=120, anchor="w")
        self.tree.pack(expand=True, fill="both")
        self.tree.bind("<<TreeviewSelect>>", self.on_select)

    def load_courses(self):
        conn = get_connection()
        cur = conn.cursor()
        cur.execute(
            "SELECT course_code || ' - ' || course_title FROM courses ORDER BY course_code")
        rows = [r[0] for r in cur.fetchall()]
        conn.close()
        self.course_cb["values"] = rows

    def load_timetable(self):
        for r in self.tree.get_children():
            self.tree.delete(r)
        conn = get_connection()
        cur = conn.cursor()
        cur.execute(
            "SELECT id, course_code || ' - ' || course_title as course, day, start_time, end_time, venue FROM timetable ORDER BY day, start_time")
        for row in cur.fetchall():
            self.tree.insert("", "end", values=row)
        conn.close()

    def add_slot(self):
        course = self.course_cb.get().strip()
        day = self.day_cb.get().strip()
        start = self.start.get().strip()
        end = self.end.get().strip()
        venue = self.venue.get().strip()
        if not (course and day and start and end and venue):
            messagebox.showerror("Validation", "Fill all fields.")
            return
        # simple clash prevention for same venue/day/time
        try:
            code, title = course.split(
                " - ", 1) if " - " in course else (course, "")
            conn = get_connection()
            cur = conn.cursor()
            cur.execute(
                "SELECT id FROM timetable WHERE venue=? AND day=? AND start_time=? AND end_time=?", (venue, day, start, end))
            if cur.fetchone():
                messagebox.showerror(
                    "Clash", "This timeslot already exists for the venue.")
                conn.close()
                return
            cur.execute("INSERT INTO timetable (course_code, course_title, day, start_time, end_time, venue) VALUES (?, ?, ?, ?, ?, ?)",
                        (code.strip(), title.strip(), day, start, end, venue))
            conn.commit()
            conn.close()
            self.load_timetable()
            messagebox.showinfo("Success", "Slot added.")
            self.clear_form()
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def on_select(self, _):
        sel = self.tree.selection()
        if not sel:
            return
        _, course, day, start, end, venue = self.tree.item(sel[0], "values")
        self.course_cb.set(course)
        self.day_cb.set(day)
        self.start.delete(0, "end")
        self.start.insert(0, start)
        self.end.delete(0, "end")
        self.end.insert(0, end)
        self.venue.delete(0, "end")
        self.venue.insert(0, venue)

    def delete_slot(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("Select", "Select a slot to delete.")
            return
        slot_id = self.tree.item(sel[0], "values")[0]
        if not messagebox.askyesno("Confirm", "Delete selected slot?"):
            return
        try:
            conn = get_connection()
            cur = conn.cursor()
            cur.execute("DELETE FROM timetable WHERE id=?", (slot_id,))
            conn.commit()
            conn.close()
            self.load_timetable()
            messagebox.showinfo("Deleted", "Slot deleted.")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def clear_form(self):
        self.course_cb.set("")
        self.day_cb.set("")
        self.start.delete(0, "end")
        self.end.delete(0, "end")
        self.venue.delete(0, "end")
