from datetime import datetime
from collections import Counter
import numpy as np
from scipy import stats
import matplotlib.pyplot as plt


class ReportGenerator:

    def __init__(self, manager):
        self.manager = manager

    # -------------------------------------------------
    # BOOKING DURATION ARRAY
    # -------------------------------------------------

    def get_booking_durations_array(self):

        durations = []

        for b in self.manager.bookings:

            if b["status"] in ["Confirmed", "Completed"]:

                hrs = self.manager.calculate_booking_duration(
                    b["booking_date"],
                    b["start_time"],
                    b["end_time"]
                )

                durations.append(hrs)

        return np.array(durations) if durations else np.array([0.0])

    # -------------------------------------------------
    # NUMPY AND SCIPY STATISTICS
    # -------------------------------------------------

    def calculate_statistics(self):

        durations = self.get_booking_durations_array()

        usage_counts = (
            np.array([
                r.get("booking_count", 0)
                for r in self.manager.resources
            ])
            if self.manager.resources else np.array([0])
        )

        total_hours = float(np.sum(durations))
        avg_duration = float(np.mean(durations))

        max_bookings = int(np.max(usage_counts))
        min_bookings = int(np.min(usage_counts))

        std_dev = (
            float(stats.tstd(durations))
            if len(durations) > 1 else 0.0
        )

        return {
            "total_booking_hours": round(total_hours, 2),
            "average_duration": round(avg_duration, 2),
            "max_resource_bookings": max_bookings,
            "min_resource_bookings": min_bookings,
            "std_dev_duration": round(std_dev, 2)
        }

    # -------------------------------------------------
    # SAVE REPORT TO FILE
    # -------------------------------------------------

    def save_report(self, report_text):

        with open("resource_reports.txt", "a") as f:
            f.write(report_text)
            f.write("\n\n")

    # -------------------------------------------------
    # GENERAL RESOURCE REPORT
    # -------------------------------------------------

    def generate_resource_report(self):

        resources = self.manager.resources
        bookings = self.manager.bookings

        stats_data = self.calculate_statistics()

        # Nested Dictionary by Category

        category_summary = {}

        for r in resources:

            cat = r.get("category", "Unknown")

            if cat not in category_summary:

                category_summary[cat] = {
                    "total": 0,
                    "available": 0,
                    "booked": 0
                }

            category_summary[cat]["total"] += 1

            if r.get("availability") == "Available":

                category_summary[cat]["available"] += 1

            else:

                category_summary[cat]["booked"] += 1

        # Booking Status

        cancelled_count = sum(
            1 for b in bookings
            if b["status"] == "Cancelled"
        )

        completed_count = sum(
            1 for b in bookings
            if b["status"] == "Completed"
        )

        # Most Frequently Booked Resource, User and Location

        res_counts = Counter(
            b["resource_id"] for b in bookings
        )

        user_counts = Counter(
            b["user_id"] for b in bookings
        )

        loc_map = {
            r["resource_id"]: r.get("location", "Unknown")
            for r in resources
        }

        loc_counts = Counter(
            loc_map.get(b["resource_id"], "Unknown")
            for b in bookings
        )

        most_booked_res = (
            res_counts.most_common(1)[0][0]
            if res_counts else "N/A"
        )

        most_active_user = (
            user_counts.most_common(1)[0][0]
            if user_counts else "N/A"
        )

        most_used_loc = (
            loc_counts.most_common(1)[0][0]
            if loc_counts else "N/A"
        )

        timestamp = datetime.now().strftime(
            "%d-%m-%Y %H:%M:%S"
        )

        report_text = (
            f"=== SMART CAMPUS RESOURCE REPORT ===\n"
            f"Generated On: {timestamp}\n"
            f"Total Resources: {len(resources)}\n"
            f"Available Resources: "
            f"{sum(1 for r in resources if r.get('availability') == 'Available')}\n"
            f"Booked Resources: "
            f"{sum(1 for r in resources if r.get('availability') != 'Available')}\n"
            f"Cancelled Bookings: {cancelled_count}\n"
            f"Completed Bookings: {completed_count}\n"
            f"Most Frequently Booked Resource ID: {most_booked_res}\n"
            f"Most Active User ID: {most_active_user}\n"
            f"Most Used Location: {most_used_loc}\n"
            f"Total Booking Hours (NumPy): "
            f"{stats_data['total_booking_hours']} hrs\n"
            f"Average Booking Duration (NumPy): "
            f"{stats_data['average_duration']} hrs\n"
            f"Maximum Resource Bookings: "
            f"{stats_data['max_resource_bookings']}\n"
            f"Minimum Resource Bookings: "
            f"{stats_data['min_resource_bookings']}\n"
            f"Duration Std Dev (SciPy): "
            f"{stats_data['std_dev_duration']}\n"
            f"Category Breakdown: {category_summary}\n"
            f"====================================\n"
        )

        self.save_report(report_text)

        return report_text

    # -------------------------------------------------
    # DAILY REPORT
    # -------------------------------------------------

    def generate_daily_report(self, report_date=None):

        if report_date is None:

            report_date = datetime.now().strftime("%d-%m-%Y")

        daily_bookings = [
            b for b in self.manager.bookings
            if b["booking_date"] == report_date
        ]

        status_counts = Counter(
            b["status"] for b in daily_bookings
        )

        total_bookings = len(daily_bookings)

        confirmed = status_counts.get("Confirmed", 0)
        completed = status_counts.get("Completed", 0)
        cancelled = status_counts.get("Cancelled", 0)

        report_text = (
            f"=== DAILY BOOKING REPORT ===\n"
            f"Report Date: {report_date}\n"
            f"Generated On: "
            f"{datetime.now().strftime('%d-%m-%Y %H:%M:%S')}\n"
            f"Total Bookings: {total_bookings}\n"
            f"Confirmed Bookings: {confirmed}\n"
            f"Completed Bookings: {completed}\n"
            f"Cancelled Bookings: {cancelled}\n"
            f"Booking Status Summary: {dict(status_counts)}\n"
            f"============================\n"
        )

        self.save_report(report_text)

        return report_text

    # -------------------------------------------------
    # MONTHLY REPORT
    # -------------------------------------------------

    def generate_monthly_report(self, month=None):

        if month is None:

            month = datetime.now().strftime("%m-%Y")

        monthly_bookings = []

        for b in self.manager.bookings:

            try:

                booking_date = datetime.strptime(
                    b["booking_date"],
                    "%d-%m-%Y"
                )

                if booking_date.strftime("%m-%Y") == month:

                    monthly_bookings.append(b)

            except ValueError:

                continue

        status_counts = Counter(
            b["status"] for b in monthly_bookings
        )

        resource_counts = Counter(
            b["resource_id"] for b in monthly_bookings
        )

        total_bookings = len(monthly_bookings)

        report_text = (
            f"=== MONTHLY BOOKING REPORT ===\n"
            f"Report Month: {month}\n"
            f"Generated On: "
            f"{datetime.now().strftime('%d-%m-%Y %H:%M:%S')}\n"
            f"Total Bookings: {total_bookings}\n"
            f"Confirmed Bookings: "
            f"{status_counts.get('Confirmed', 0)}\n"
            f"Completed Bookings: "
            f"{status_counts.get('Completed', 0)}\n"
            f"Cancelled Bookings: "
            f"{status_counts.get('Cancelled', 0)}\n"
            f"Resource-wise Booking Summary: "
            f"{dict(resource_counts)}\n"
            f"Booking Status Summary: "
            f"{dict(status_counts)}\n"
            f"==============================\n"
        )

        self.save_report(report_text)

        return report_text

    # -------------------------------------------------
    # MATPLOTLIB GRAPHS
    # -------------------------------------------------

    def generate_graphs(self):

        if not self.manager.bookings:

            return False

        # Create space for five graphs

        fig, axs = plt.subplots(
            3, 2,
            figsize=(14, 12)
        )

        fig.suptitle(
            "Smart Campus Resource Usage Analytics",
            fontsize=16
        )

        # 1. Resource-wise Booking Graph

        res_counts = Counter(
            b["resource_id"]
            for b in self.manager.bookings
        )

        axs[0, 0].bar(
            res_counts.keys(),
            res_counts.values()
        )

        axs[0, 0].set_title(
            "Resource-wise Bookings"
        )

        axs[0, 0].set_ylabel("Bookings")

        axs[0, 0].tick_params(
            axis="x",
            rotation=45
        )

        # 2. Location-wise Booking Graph

        loc_map = {
            r["resource_id"]: r.get("location", "Unknown")
            for r in self.manager.resources
        }

        loc_counts = Counter(
            loc_map.get(b["resource_id"], "Unknown")
            for b in self.manager.bookings
        )

        axs[0, 1].bar(
            loc_counts.keys(),
            loc_counts.values()
        )

        axs[0, 1].set_title(
            "Location-wise Bookings"
        )

        axs[0, 1].tick_params(
            axis="x",
            rotation=45
        )

        # 3. Daily Booking Graph

        date_counts = Counter(
            b["booking_date"]
            for b in self.manager.bookings
        )

        sorted_dates = sorted(
            date_counts.keys(),
            key=lambda d: datetime.strptime(d, "%d-%m-%Y")
        )

        sorted_counts = [
            date_counts[d] for d in sorted_dates
        ]

        axs[1, 0].plot(
            sorted_dates,
            sorted_counts,
            marker="o"
        )

        axs[1, 0].set_title(
            "Daily Bookings Trend"
        )

        axs[1, 0].set_ylabel("Bookings")

        axs[1, 0].tick_params(
            axis="x",
            rotation=45
        )

        # 4. Booking Status Graph

        status_counts = Counter(
            b["status"]
            for b in self.manager.bookings
        )

        axs[1, 1].pie(
            status_counts.values(),
            labels=status_counts.keys(),
            autopct="%1.1f%%"
        )

        axs[1, 1].set_title(
            "Booking Status Distribution"
        )

        # 5. Booking Duration Graph

        duration_bookings = [
            b for b in self.manager.bookings
            if b["status"] in ["Confirmed", "Completed"]
        ]

        booking_ids = [
            b["booking_id"]
            for b in duration_bookings
        ]

        durations = [
            self.manager.calculate_booking_duration(
                b["booking_date"],
                b["start_time"],
                b["end_time"]
            )
            for b in duration_bookings
        ]

        if durations:

            axs[2, 0].bar(
                booking_ids,
                durations
            )

            axs[2, 0].set_title(
                "Booking Duration"
            )

            axs[2, 0].set_ylabel(
                "Duration (Hours)"
            )

            axs[2, 0].tick_params(
                axis="x",
                rotation=45
            )

        else:

            axs[2, 0].set_title(
                "Booking Duration - No Data"
            )

        # Hide the unused sixth graph area

        axs[2, 1].axis("off")

        plt.tight_layout()

        plt.show()

        return True