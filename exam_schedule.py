import tkinter as tk
from tkinter import ttk, messagebox
from database import get_connection


class ExamScheduleFrame(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent)

        form_frame = tk.Frame(self)
        form_frame.pack(fill="x", pady=5)

        tk.Label(form_frame, text="Course Code").grid(row=0, column=0)
        tk.Label(form_frame, text="Course Title").grid(row=0, column=1)
        tk.Label(form_frame, text="Date").grid(row=0, column=2)
        tk.Label(form_frame, text="Time").grid(row=0, column=3)
        tk.Label(form_frame, text="Venue").grid(row=0, column=4)

        self.course_code = tk.Entry(form_frame)
        self.course_title = tk.Entry(form_frame)
        self.date = tk.Entry(form_frame)
        self.time = tk.Entry(form_frame)
        self.venue = tk.Entry(form_frame)

        self.course_code.grid(row=1, column=0)
        self.course_title.grid(row=1, column=1)
        self.date.grid(row=1, column=2)
        self.time.grid(row=1, column=3)
        self.venue.grid(row=1, column=4)

        tk.Button(form_frame, text="Add", command=self.add_exam).grid(
            row=1, column=5, padx=5)

        self.tree = ttk.Treeview(self, columns=(
            "code", "title", "date", "time", "venue"), show="headings")
        self.tree.heading("code", text="Course Code")
        self.tree.heading("title", text="Course Title")
        self.tree.heading("date", text="Date")
        self.tree.heading("time", text="Time")
        self.tree.heading("venue", text="Venue")
        self.tree.pack(expand=True, fill="both")

        self.load_data()

    def add_exam(self):
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("INSERT INTO exam_schedule (course_code, course_title, date, time, venue) VALUES (?, ?, ?, ?, ?)",
                       (self.course_code.get(), self.course_title.get(), self.date.get(), self.time.get(), self.venue.get()))
        conn.commit()
        conn.close()
        self.load_data()
        messagebox.showinfo("Success", "Exam schedule added.")

    def load_data(self):
        for i in self.tree.get_children():
            self.tree.delete(i)
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT course_code, course_title, date, time, venue FROM exam_schedule")
        for row in cursor.fetchall():
            self.tree.insert("", "end", values=row)
        conn.close()
