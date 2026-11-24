import tkinter as tk
from tkinter import messagebox, simpledialog, scrolledtext
from manager import BookingManager
from analytics import ReportGenerator


class CampusApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Smart Campus Resource Sharing & Booking System")
        self.root.geometry("920x620")

        self.manager = BookingManager()
        self.reporter = ReportGenerator(self.manager)

        # Header
        header = tk.Label(
            root,
            text="Smart Campus Resource Sharing & Booking System",
            font=("Arial", 16, "bold"),
            bg="#1f4e78",
            fg="white",
            pady=10
        )
        header.pack(fill=tk.X)

        # Left Navigation Frame (Section 17 Buttons)
        btn_frame = tk.Frame(root, padx=15, pady=15)
        btn_frame.pack(side=tk.LEFT, fill=tk.Y)

        buttons = [
            ("Add Resource", self.ui_add_resource),
            ("Display Resources", self.ui_display_resources),
            ("Register User", self.ui_register_user),
            ("Book Resource", self.ui_book_resource),
            ("Search Resource", self.ui_search_resource),
            ("Check Availability", self.ui_check_availability),
            ("Cancel Booking", self.ui_cancel_booking),
            ("Display Bookings", self.ui_display_bookings),
            ("Generate Report", self.ui_generate_report),
            ("Display Statistics & Graphs", self.ui_display_stats),
            ("Exit", root.quit)
        ]

        for text, cmd in buttons:
            tk.Button(
                btn_frame,
                text=text,
                command=cmd,
                width=24,
                pady=5,
                font=("Arial", 10)
            ).pack(pady=3)

        # Right Output Display Area
        self.output = scrolledtext.ScrolledText(root, width=75, height=30, font=("Consolas", 10))
        self.output.pack(side=tk.RIGHT, padx=15, pady=15, fill=tk.BOTH, expand=True)
        self.log("System Ready. Click any button on the left to begin.")

    def log(self, text):
        self.output.delete("1.0", tk.END)
        self.output.insert(tk.END, text)

    def ui_add_resource(self):
        res_id = simpledialog.askstring("Add Resource", "Resource ID (e.g., RES001):")
        if not res_id:
            return
        name = simpledialog.askstring("Add Resource", "Resource Name (e.g., Projector):")
        category = simpledialog.askstring("Add Resource", "Category (e.g., Electronic Equipment / Room):")
        location = simpledialog.askstring("Add Resource", "Location (e.g., Room 406):")
        qty = simpledialog.askinteger("Add Resource", "Quantity:", minvalue=1)
        extra = simpledialog.askstring("Add Resource", "Condition (e.g., Good) or Capacity:")

        ok, msg = self.manager.add_resource(res_id, name, category, location, qty, extra or "Good")
        messagebox.showinfo("Add Resource", msg)
        self.ui_display_resources()

    def ui_display_resources(self):
        sorted_res = self.manager.get_sorted_resources_by_popularity()
        lines = ["--- CAMPUS RESOURCES (Sorted by Booking Popularity) ---\n"]
        for r in sorted_res:
            lines.append(
                f"ID: {r['resource_id']} | {r['name']} ({r['category']}) | "
                f"Loc: {r['location']} | Qty: {r['quantity']} | Status: {r['availability']}"
            )
        self.log("\n".join(lines) if sorted_res else "No resources added yet.")

    def ui_register_user(self):
        uid = simpledialog.askstring("Register User", "User ID (e.g., U001):")
        if not uid:
            return
        name = simpledialog.askstring("Register User", "Full Name:")
        utype = simpledialog.askstring("Register User", "User Type (Student/Teacher):")
        dept = simpledialog.askstring("Register User", "Department:")
        sem = simpledialog.askinteger("Register User", "Semester (0 if Teacher):", minvalue=0)
        email = simpledialog.askstring("Register User", "Email:")
        contact = simpledialog.askstring("Register User", "Contact Number:")

        ok, msg = self.manager.register_user(uid, name, utype, dept, sem, email, contact)
        messagebox.showinfo("Register User", msg)

    def ui_book_resource(self):
        bid = simpledialog.askstring("Book Resource", "Booking ID (e.g., B001):")
        if not bid:
            return
        uid = simpledialog.askstring("Book Resource", "User ID (e.g., U001):")
        rid = simpledialog.askstring("Book Resource", "Resource ID (e.g., RES001):")
        date_str = simpledialog.askstring("Book Resource", "Date (DD-MM-YYYY):")
        start_t = simpledialog.askstring("Book Resource", "Start Time (e.g., 10:00 AM):")
        end_t = simpledialog.askstring("Book Resource", "End Time (e.g., 12:00 PM):")
        purpose = simpledialog.askstring("Book Resource", "Purpose (e.g., Seminar):")

        status, msg = self.manager.book_resource(bid, uid, rid, date_str, start_t, end_t, purpose)
        messagebox.showinfo(f"Booking Status: {status}", msg)
        self.ui_display_bookings()

    def ui_search_resource(self):
        kw = simpledialog.askstring("Search Resource", "Enter Name, Category, Location, or Condition:")
        if not kw:
            return
        results = self.manager.search_resource(kw)
        lines = [f"--- SEARCH RESULTS FOR '{kw}' ---\n"]
        for r in results:
            lines.append(f"{r['resource_id']} - {r['name']} | {r['category']} | {r['location']} | {r['availability']}")
        self.log("\n".join(lines) if results else "No matching resources found.")

    def ui_check_availability(self):
        rid = simpledialog.askstring("Check Availability", "Enter Resource ID:")
        if not rid:
            return
        res = self.manager.search_resource_recursively(self.manager.resources, 0, rid)
        if res:
            messagebox.showinfo("Availability", f"{res['name']} ({rid}) is currently: {res['availability']}")
        else:
            messagebox.showerror("Error", "Resource ID not found.")

    def ui_cancel_booking(self):
        bid = simpledialog.askstring("Cancel Booking", "Enter Booking ID to cancel:")
        if not bid:
            return
        ok, msg = self.manager.cancel_booking(bid)
        messagebox.showinfo("Cancel Booking", msg)
        self.ui_display_bookings()

    def ui_display_bookings(self):
        bookings = self.manager.get_sorted_bookings_by_date()
        lines = ["--- ALL BOOKINGS ---\n"]
        for b in bookings:
            lines.append(
                f"ID: {b['booking_id']} | User: {b['user_id']} | Res: {b['resource_id']} | "
                f"Date: {b['booking_date']} ({b['start_time']} - {b['end_time']}) | Status: {b['status']}"
            )
        self.log("\n".join(lines) if bookings else "No bookings recorded yet.")

    def ui_generate_report(self):
        report = self.reporter.generate_resource_report()
        self.log(report)
        messagebox.showinfo("Report Saved", "Report saved to resource_reports.txt")

    def ui_display_stats(self):
        stats_data = self.reporter.calculate_statistics()
        text = (
            "--- NUMPY & SCIPY STATISTICAL ANALYSIS ---\n\n"
            f"Total Booking Hours: {stats_data['total_booking_hours']} hrs\n"
            f"Average Booking Duration: {stats_data['average_duration']} hrs\n"
            f"Max Bookings on a Resource: {stats_data['max_resource_bookings']}\n"
            f"Min Bookings on a Resource: {stats_data['min_resource_bookings']}\n"
            f"Std Deviation of Duration (SciPy): {stats_data['std_dev_duration']}\n"
        )
        self.log(text)
        if not self.reporter.generate_graphs():
            messagebox.showinfo("Graphs", "Add at least one booking first to view graphs.")


if __name__ == "__main__":
    root = tk.Tk()
    app = CampusApp(root)
    root.mainloop()