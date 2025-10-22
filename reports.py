# reports.py
import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from tkinter import messagebox, filedialog
import csv
from database import get_connection


class ReportsFrame(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent, padding=10)
        ttk.Label(self, text="Reports", font=(
            "Segoe UI", 16, "bold")).pack(anchor="w", pady=(0, 8))
        self.build_ui()

    def build_ui(self):
        btns = ttk.Frame(self)
        btns.pack(fill="x", pady=6)
        ttk.Button(btns, text="Export Timetable CSV", bootstyle=PRIMARY,
                   command=self.export_timetable).pack(side="left", padx=4)
        ttk.Button(btns, text="Export Exams CSV", bootstyle=PRIMARY,
                   command=self.export_exams).pack(side="left", padx=4)
        ttk.Button(btns, text="Show Summary", bootstyle=INFO,
                   command=self.show_summary).pack(side="left", padx=4)

        self.txt = ttk.Text(self, height=18)
        self.txt.pack(expand=True, fill="both", pady=8)

    def export_timetable(self):
        conn = get_connection()
        cur = conn.cursor()
        cur.execute(
            "SELECT course_code, course_title, day, start_time, end_time, venue FROM timetable ORDER BY day, start_time")
        rows = cur.fetchall()
        conn.close()
        if not rows:
            messagebox.showinfo("No data", "No timetable data to export.")
            return
        path = filedialog.asksaveasfilename(
            defaultextension=".csv", filetypes=[("CSV", "*.csv")])
        if not path:
            return
        try:
            with open(path, "w", newline="", encoding="utf-8") as f:
                w = csv.writer(f)
                w.writerow(["course_code", "course_title", "day",
                           "start_time", "end_time", "venue"])
                w.writerows(rows)
            messagebox.showinfo("Exported", f"Timetable exported to {path}")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def export_exams(self):
        conn = get_connection()
        cur = conn.cursor()
        cur.execute(
            "SELECT course_code, course_title, date, time, venue FROM exam_schedule ORDER BY date")
        rows = cur.fetchall()
        conn.close()
        if not rows:
            messagebox.showinfo("No data", "No exam data to export.")
            return
        path = filedialog.asksaveasfilename(
            defaultextension=".csv", filetypes=[("CSV", "*.csv")])
        if not path:
            return
        try:
            with open(path, "w", newline="", encoding="utf-8") as f:
                w = csv.writer(f)
                w.writerow(["course_code", "course_title",
                           "date", "time", "venue"])
                w.writerows(rows)
            messagebox.showinfo("Exported", f"Exams exported to {path}")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def show_summary(self):
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("SELECT COUNT(*) FROM courses")
        total_courses = cur.fetchone()[0]
        cur.execute("SELECT COUNT(*) FROM timetable")
        total_slots = cur.fetchone()[0]
        cur.execute("SELECT COUNT(*) FROM exam_schedule")
        total_exams = cur.fetchone()[0]
        cur.execute("SELECT course_code, course_title FROM courses WHERE course_code NOT IN (SELECT DISTINCT course_code FROM timetable) ORDER BY course_code")
        without_tt = cur.fetchall()
        conn.close()

        self.txt.delete("1.0", "end")
        self.txt.insert("end", f"Total courses: {total_courses}\n")
        self.txt.insert("end", f"Timetable slots: {total_slots}\n")
        self.txt.insert("end", f"Scheduled exams: {total_exams}\n\n")
        self.txt.insert("end", "Courses without timetable:\n")
        if without_tt:
            for c in without_tt:
                self.txt.insert("end", f" - {c[0]} : {c[1]}\n")
        else:
            self.txt.insert("end", " None\n")
