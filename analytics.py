from datetime import datetime
from collections import Counter
import numpy as np
from scipy import stats
import matplotlib.pyplot as plt


class ReportGenerator:
    def __init__(self, manager):
        self.manager = manager

    def get_booking_durations_array(self):
        durations = []
        for b in self.manager.bookings:
            if b["status"] in ["Confirmed", "Completed"]:
                hrs = self.manager.calculate_booking_duration(
                    b["booking_date"], b["start_time"], b["end_time"]
                )
                durations.append(hrs)
        return np.array(durations) if durations else np.array([0.0])

    # --- NUMPY & SCIPY STATISTICS (Section 18) ---
    def calculate_statistics(self):
        durations = self.get_booking_durations_array()
        usage_counts = (
            np.array([r.get("booking_count", 0) for r in self.manager.resources])
            if self.manager.resources else np.array([0])
        )

        total_hours = float(np.sum(durations))
        avg_duration = float(np.mean(durations))
        max_bookings = int(np.max(usage_counts))
        min_bookings = int(np.min(usage_counts))
        std_dev = float(stats.tstd(durations)) if len(durations) > 1 else 0.0

        return {
            "total_booking_hours": round(total_hours, 2),
            "average_duration": round(avg_duration, 2),
            "max_resource_bookings": max_bookings,
            "min_resource_bookings": min_bookings,
            "std_dev_duration": round(std_dev, 2)
        }

    # --- NESTED DICTIONARY & REPORT GENERATION (Sections 8I, 9, 14) ---
    def generate_resource_report(self):
        resources = self.manager.resources
        bookings = self.manager.bookings
        stats_data = self.calculate_statistics()

        # Nested Dictionary by Category (Section 9)
        category_summary = {}
        for r in resources:
            cat = r["category"]
            if cat not in category_summary:
                category_summary[cat] = {"total": 0, "available": 0, "booked": 0}
            category_summary[cat]["total"] += 1
            if r["availability"] == "Available":
                category_summary[cat]["available"] += 1
            else:
                category_summary[cat]["booked"] += 1

        cancelled_count = sum(1 for b in bookings if b["status"] == "Cancelled")
        completed_count = sum(1 for b in bookings if b["status"] == "Completed")

        # Most frequent resource, user, location
        res_counts = Counter(b["resource_id"] for b in bookings)
        user_counts = Counter(b["user_id"] for b in bookings)
        loc_map = {r["resource_id"]: r["location"] for r in resources}
        loc_counts = Counter(loc_map.get(b["resource_id"], "Unknown") for b in bookings)

        most_booked_res = res_counts.most_common(1)[0][0] if res_counts else "N/A"
        most_active_user = user_counts.most_common(1)[0][0] if user_counts else "N/A"
        most_used_loc = loc_counts.most_common(1)[0][0] if loc_counts else "N/A"

        timestamp = datetime.now().strftime("%d-%m-%Y %H:%M:%S")
        report_text = (
            f"=== SMART CAMPUS RESOURCE REPORT ===\n"
            f"Generated On: {timestamp}\n"
            f"Total Resources: {len(resources)}\n"
            f"Available Resources: {sum(1 for r in resources if r['availability'] == 'Available')}\n"
            f"Booked Resources: {sum(1 for r in resources if r['availability'] != 'Available')}\n"
            f"Cancelled Bookings: {cancelled_count}\n"
            f"Completed Bookings: {completed_count}\n"
            f"Most Frequently Booked Resource ID: {most_booked_res}\n"
            f"Most Active User ID: {most_active_user}\n"
            f"Most Used Location: {most_used_loc}\n"
            f"Total Booking Hours (NumPy): {stats_data['total_booking_hours']} hrs\n"
            f"Average Booking Duration (NumPy): {stats_data['average_duration']} hrs\n"
            f"Duration Std Dev (SciPy): {stats_data['std_dev_duration']}\n"
            f"Category Breakdown: {category_summary}\n"
            f"====================================\n\n"
        )

        with open("resource_reports.txt", "a") as f:
            f.write(report_text)

        return report_text

    # --- MATPLOTLIB GRAPHS (Section 18) ---
    def generate_graphs(self):
        if not self.manager.bookings:
            return False

        fig, axs = plt.subplots(2, 2, figsize=(12, 8))
        fig.suptitle("Smart Campus Resource Usage Analytics", fontsize=14)

        # 1. Resource-wise Booking Graph
        res_counts = Counter(b["resource_id"] for b in self.manager.bookings)
        axs[0, 0].bar(res_counts.keys(), res_counts.values(), color="steelblue")
        axs[0, 0].set_title("Resource-wise Bookings")
        axs[0, 0].set_ylabel("Bookings")
        axs[0, 0].tick_params(axis="x", rotation=45)

        # 2. Location-wise Booking Graph
        loc_map = {r["resource_id"]: r["location"] for r in self.manager.resources}
        loc_counts = Counter(loc_map.get(b["resource_id"], "Unknown") for b in self.manager.bookings)
        axs[0, 1].bar(loc_counts.keys(), loc_counts.values(), color="teal")
        axs[0, 1].set_title("Location-wise Bookings")
        axs[0, 1].tick_params(axis="x", rotation=45)

        # 3. Daily Booking Graph
        date_counts = Counter(b["booking_date"] for b in self.manager.bookings)
        axs[1, 0].plot(list(date_counts.keys()), list(date_counts.values()), marker="o", color="darkorange")
        axs[1, 0].set_title("Daily Bookings Trend")
        axs[1, 0].tick_params(axis="x", rotation=30)

        # 4. Booking Status Graph
        status_counts = Counter(b["status"] for b in self.manager.bookings)
        axs[1, 1].pie(status_counts.values(), labels=status_counts.keys(), autopct="%1.1f%%")
        axs[1, 1].set_title("Booking Status Distribution")

        plt.tight_layout()
        plt.show()
        return True