import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from login import LoginFrame
from dashboard import DashboardFrame


class AcadPlanApp(ttk.Window):
    def __init__(self):
        super().__init__(title="Academic Planning System - Kogi State Polytechnic", themename="flatly")
        self.geometry("1000x600")
        self.resizable(False, False)

        self.container = ttk.Frame(self)
        self.container.pack(fill="both", expand=True)

        self.show_login()

    def show_login(self):
        for widget in self.container.winfo_children():
            widget.destroy()
        login_frame = LoginFrame(self.container, self.on_login_success)
        login_frame.pack(fill="both", expand=True)

    def on_login_success(self, username, role):
        for widget in self.container.winfo_children():
            widget.destroy()
        dashboard = DashboardFrame(self.container, username, role, self.logout)
        dashboard.pack(fill="both", expand=True)

    def logout(self):
        self.show_login()


if __name__ == "__main__":
    app = AcadPlanApp()
    app.mainloop()
