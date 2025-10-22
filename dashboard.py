import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from courses import CoursesFrame
from timetable import TimetableFrame
from exams import ExamsFrame
from reports import ReportsFrame


class DashboardFrame(ttk.Frame):
    def __init__(self, parent, username, role, logout_callback):
        super().__init__(parent)
        self.username = username
        self.role = role
        self.logout_callback = logout_callback

        # Sidebar
        sidebar = ttk.Frame(self, width=200, padding=10, bootstyle=SECONDARY)
        sidebar.pack(side="left", fill="y")

        ttk.Label(sidebar, text=f"Welcome, {username}", font=(
            "Segoe UI", 12, "bold")).pack(pady=10)

        ttk.Button(sidebar, text="📚 Courses", bootstyle=INFO,
                   command=lambda: self.show(CoursesFrame)).pack(fill="x", pady=5)
        ttk.Button(sidebar, text="🗓 Timetable", bootstyle=INFO,
                   command=lambda: self.show(TimetableFrame)).pack(fill="x", pady=5)
        ttk.Button(sidebar, text="📝 Exams", bootstyle=INFO,
                   command=lambda: self.show(ExamsFrame)).pack(fill="x", pady=5)
        ttk.Button(sidebar, text="📊 Reports", bootstyle=INFO,
                   command=lambda: self.show(ReportsFrame)).pack(fill="x", pady=5)
        ttk.Button(sidebar, text="🚪 Logout", bootstyle=DANGER,
                   command=self.logout_callback).pack(fill="x", pady=5)

        # Content area
        self.content = ttk.Frame(self, padding=10)
        self.content.pack(side="right", fill="both", expand=True)

        self.show(CoursesFrame)

    def show(self, frame_class):
        for widget in self.content.winfo_children():
            widget.destroy()
        frame_class(self.content).pack(fill="both", expand=True)
