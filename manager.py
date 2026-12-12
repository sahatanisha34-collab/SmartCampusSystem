import os
import ast
from datetime import datetime
from models import Equipment, Room, SportsResource, User, Booking


class BookingManager:

    def __init__(self):
        self.resources = []
        self.users = []
        self.bookings = []
        self.load_all_data()

    # ==========================================
    # 1. FILE HANDLING
    # ==========================================

    def save_resources_to_file(self):
        with open("resources.txt", "w") as f:
            for r in self.resources:
                f.write(str(r) + "\n")

    def load_resources_from_file(self):
        self.resources = []

        if os.path.exists("resources.txt"):
            with open("resources.txt", "r") as f:
                for line in f:
                    if line.strip():
                        self.resources.append(ast.literal_eval(line.strip()))

    def save_users_to_file(self):
        with open("users.txt", "w") as f:
            for u in self.users:
                f.write(str(u) + "\n")

    def load_users_from_file(self):
        self.users = []

        if os.path.exists("users.txt"):
            with open("users.txt", "r") as f:
                for line in f:
                    if line.strip():
                        self.users.append(ast.literal_eval(line.strip()))

    def save_bookings_to_file(self):
        with open("bookings.txt", "w") as f:
            for b in self.bookings:
                f.write(str(b) + "\n")

    def load_bookings_from_file(self):
        self.bookings = []

        if os.path.exists("bookings.txt"):
            with open("bookings.txt", "r") as f:
                for line in f:
                    if line.strip():
                        booking = ast.literal_eval(line.strip())
                        booking.setdefault("quantity", 1)
                        self.bookings.append(booking)

    def load_all_data(self):
        self.load_resources_from_file()
        self.load_users_from_file()
        self.load_bookings_from_file()

    # ==========================================
    # 2. RECURSIVE RESOURCE SEARCH
    # ==========================================

    def search_resource_recursively(self, resources, index, resource_id):

        if index == len(resources):
            return None

        if resources[index]["resource_id"].lower() == resource_id.lower():
            return resources[index]

        return self.search_resource_recursively(
            resources, index + 1, resource_id
        )

    # ==========================================
    # 3. RESOURCE MANAGEMENT
    # ==========================================

    def validate_resource_data(self, res_id, name, qty):

        if not res_id.strip() or not name.strip():
            return False, "Resource ID and Name cannot be empty."

        try:
            qty = int(qty)
        except (ValueError, TypeError):
            return False, "Quantity must be a valid number."

        if qty <= 0:
            return False, "Quantity must be greater than 0."

        if self.search_resource_recursively(self.resources, 0, res_id):
            return False, "Resource ID already exists."

        return True, "Valid"

    def add_resource(self, res_id, name, category, location, qty, extra_attr="Good"):

        valid, msg = self.validate_resource_data(res_id, name, qty)

        if not valid:
            return False, msg

        if category.lower() in [
            "room", "seminar hall",
            "classroom", "computer laboratory"
        ]:

            obj = Room(
                res_id, name, category, location, qty, extra_attr
            )

        elif "sport" in category.lower():

            obj = SportsResource(
                res_id, name, category, location, qty, extra_attr
            )

        else:

            obj = Equipment(
                res_id, name, category, location, qty, extra_attr
            )

        self.resources.append(obj.to_dict())
        self.save_resources_to_file()

        return True, "Resource added successfully."

    def display_resources(self):
        return self.resources

    def search_resource(self, keyword):

        kw = keyword.strip().lower()
        results = []

        for r in self.resources:

            if (
                kw in r["name"].lower()
                or kw in r["category"].lower()
                or kw in r["location"].lower()
                or kw in r["availability"].lower()
                or kw in str(r.get("condition", "")).lower()
            ):
                results.append(r)

        return results

    # ==========================================
    # 4. USER MANAGEMENT
    # ==========================================

    def register_user(self, user_id, name, user_type, dept, sem, email, contact):

        if not user_id.strip() or not name.strip():
            return False, "User ID and Name are required."

        for u in self.users:
            if u["user_id"] == user_id:
                return False, "User ID already registered."

        user = User(user_id, name, user_type, dept, sem, email, contact)

        self.users.append(user.to_dict())
        self.save_users_to_file()

        return True, "User registered successfully."

    def display_users(self):
        return self.users

    # ==========================================
    # 5. DATE AND TIME MANAGEMENT
    # ==========================================

    def parse_datetime(self, date_str, time_str):

        return datetime.strptime(
            f"{date_str} {time_str}",
            "%d-%m-%Y %I:%M %p"
        )

    def calculate_booking_duration(self, date_str, start_time, end_time):

        start_dt = self.parse_datetime(date_str, start_time)
        end_dt = self.parse_datetime(date_str, end_time)

        return (end_dt - start_dt).total_seconds() / 3600.0

    def validate_booking_time(self, date_str, start_time, end_time, max_hours=4):

        try:
            start_dt = self.parse_datetime(date_str, start_time)
            end_dt = self.parse_datetime(date_str, end_time)

        except ValueError:
            return False, (
                "Invalid format. Use DD-MM-YYYY and HH:MM AM/PM."
            )

        if start_dt < datetime.now():
            return False, "Booking date/time cannot be in the past."

        if start_dt >= end_dt:
            return False, "Start time must be before end time."

        duration = (end_dt - start_dt).total_seconds() / 3600

        if duration > max_hours:
            return False, (
                f"Booking duration exceeds {max_hours} hours limit."
            )

        return True, "Valid"

    # ==========================================
    # 6. BOOKING CONFLICT DETECTION
    # ==========================================

    def check_booking_conflict(
        self, user_id, resource_id, date_str,
        start_time, end_time, requested_quantity=1
    ):

        try:
            requested_quantity = int(requested_quantity)
        except (ValueError, TypeError):
            return True, "Quantity must be a valid number."

        if requested_quantity <= 0:
            return True, "Quantity must be greater than zero."

        new_start = self.parse_datetime(date_str, start_time)
        new_end = self.parse_datetime(date_str, end_time)

        resource = self.search_resource_recursively(
            self.resources, 0, resource_id
        )

        if not resource:
            return True, "Resource not found."

        if resource["availability"] != "Available":
            return True, "Resource is unavailable."

        total_quantity = int(resource["quantity"])

        if requested_quantity > total_quantity:
            return True, "Requested quantity exceeds total resource quantity."

        overlapping_quantity = 0

        for b in self.bookings:

            if b["status"] not in ["Confirmed", "Pending"]:
                continue

            if b["booking_date"] != date_str:
                continue

            existing_start = self.parse_datetime(
                b["booking_date"], b["start_time"]
            )

            existing_end = self.parse_datetime(
                b["booking_date"], b["end_time"]
            )

            overlap = (
                new_start < existing_end
                and new_end > existing_start
            )

            if overlap:

                if b["user_id"] == user_id:
                    return True, (
                        "Conflict: User already has an overlapping booking."
                    )

                if b["resource_id"].lower() == resource_id.lower():

                    overlapping_quantity += int(
                        b.get("quantity", 1)
                    )

        available_quantity = total_quantity - overlapping_quantity

        if requested_quantity > available_quantity:
            return True, (
                f"Only {available_quantity} units are available."
            )

        return False, "No Conflict"

    # ==========================================
    # 7. BOOKING STATUS CLASSIFICATION
    # ==========================================

    def check_booking_status(self, resource_available, conflict, valid_data):

        if not valid_data:
            return "Invalid"

        elif conflict:
            return "Conflict"

        elif resource_available:
            return "Confirmed"

        else:
            return "Pending"

    # ==========================================
    # 8. BOOK RESOURCE - QUANTITY BASED
    # ==========================================

    def book_resource(
        self, booking_id, user_id, resource_id,
        date_str, start_time, end_time, purpose, quantity=1
    ):

        for b in self.bookings:
            if b["booking_id"] == booking_id:
                return "Invalid", "Booking ID already exists."

        user_exists = any(
            u["user_id"] == user_id for u in self.users
        )

        resource = self.search_resource_recursively(
            self.resources, 0, resource_id
        )

        if not user_exists or not resource:
            return "Invalid", "User ID or Resource ID does not exist."

        try:
            quantity = int(quantity)
        except (ValueError, TypeError):
            return "Invalid", "Please enter a valid quantity."

        if quantity <= 0:
            return "Invalid", "Quantity must be greater than zero."

        valid_time, time_msg = self.validate_booking_time(
            date_str, start_time, end_time
        )

        if not valid_time:
            return "Invalid", time_msg

        conflict, conflict_msg = self.check_booking_conflict(
            user_id, resource_id,
            date_str, start_time, end_time,
            quantity
        )

        status = self.check_booking_status(
            True, conflict, valid_time
        )

        if status != "Confirmed":
            return status, conflict_msg

        booking = Booking(
            booking_id, user_id, resource_id,
            date_str, start_time, end_time,
            purpose, status, quantity
        )

        self.bookings.append(booking.to_dict())

        resource["booking_count"] = (
            resource.get("booking_count", 0) + 1
        )

        self.save_bookings_to_file()
        self.save_resources_to_file()

        return "Confirmed", f"Booking {booking_id} confirmed!"

    # ==========================================
    # 9. CANCEL BOOKING
    # ==========================================

    def cancel_booking(self, booking_id):

        for b in self.bookings:

            if b["booking_id"] == booking_id:

                if b["status"] == "Cancelled":
                    return False, "Booking is already cancelled."

                if b["status"] == "Completed":
                    return False, "Completed booking cannot be cancelled."

                b["status"] = "Cancelled"

                with open("cancelled_bookings.txt", "a") as f:
                    f.write(str(b) + "\n")

                self.save_bookings_to_file()

                return True, f"Booking {booking_id} cancelled."

        return False, "Booking ID not found."

    # ==========================================
    # 10. DISPLAY USER BOOKINGS
    # ==========================================

    def display_user_bookings(self, user_id):

        return [
            b for b in self.bookings
            if b["user_id"] == user_id
        ]

    # ==========================================
    # 11. UPDATE BOOKING STATUS
    # ==========================================

    def update_booking_status(self, booking_id, new_status):

        allowed_statuses = [
            "Confirmed", "Pending",
            "Cancelled", "Completed"
        ]

        if new_status not in allowed_statuses:
            return False, "Invalid booking status."

        for b in self.bookings:

            if b["booking_id"] == booking_id:

                if b["status"] == "Cancelled":
                    return False, "Cancelled booking cannot be updated."

                if b["status"] == "Completed":
                    return False, "Completed booking cannot be updated."

                b["status"] = new_status

                self.save_bookings_to_file()

                return True, f"Status updated to {new_status}."

        return False, "Booking not found."

    # ==========================================
    # 12. LAMBDA SORTING
    # ==========================================

    def get_sorted_resources_by_popularity(self):

        return sorted(
            self.resources,
            key=lambda r: r.get("booking_count", 0),
            reverse=True
        )

    def get_sorted_bookings_by_date(self):

        return sorted(
            self.bookings,
            key=lambda b: datetime.strptime(
                b["booking_date"], "%d-%m-%Y"
            )
        )
