import os
import ast
from datetime import datetime
from models import Equipment, Room, SportsResource, User, Booking


class BookingManager:
    def __init__(self):
        self.resources = []  # List of resource dictionaries (Section 9)
        self.users = []      # List of user dictionaries (Section 9)
        self.bookings = []   # List of booking dictionaries (Section 9)
        self.load_all_data()

    # --- FILE HANDLING (Section 14) ---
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
                        self.bookings.append(ast.literal_eval(line.strip()))

    def load_all_data(self):
        self.load_resources_from_file()
        self.load_users_from_file()
        self.load_bookings_from_file()

    # --- RECURSION REQUIREMENT (Section 11) ---
    def search_resource_recursively(self, resources, index, resource_id):
        if index == len(resources):
            return None
        if resources[index]["resource_id"].lower() == resource_id.lower():
            return resources[index]
        return self.search_resource_recursively(resources, index + 1, resource_id)

    # --- RESOURCE & USER MANAGEMENT (Sections 8A, 8C, 8D, 10) ---
    def validate_resource_data(self, res_id, name, qty):
        if not res_id.strip() or not name.strip():
            return False, "Resource ID and Name cannot be empty."
        if int(qty) <= 0:
            return False, "Quantity must be greater than 0."
        if self.search_resource_recursively(self.resources, 0, res_id):
            return False, "Resource ID already exists."
        return True, "Valid"

    def add_resource(self, res_id, name, category, location, qty, extra_attr="Good"):
        valid, msg = self.validate_resource_data(res_id, name, qty)
        if not valid:
            return False, msg

        if category.lower() in ["room", "seminar hall", "classroom", "computer laboratory"]:
            obj = Room(res_id, name, category, location, qty, extra_attr)
        elif "sport" in category.lower():
            obj = SportsResource(res_id, name, category, location, qty, extra_attr)
        else:
            obj = Equipment(res_id, name, category, location, qty, extra_attr)

        self.resources.append(obj.to_dict())
        self.save_resources_to_file()
        return True, "Resource added successfully."

    def display_resources(self):
        return self.resources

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

    def search_resource(self, keyword):
        kw = keyword.strip().lower()
        results = []
        for r in self.resources:
            if (kw in r["name"].lower() or
                kw in r["category"].lower() or
                kw in r["location"].lower() or
                kw in r["availability"].lower() or
                kw in str(r.get("condition", "")).lower()):
                results.append(r)
        return results

    # --- DATE, TIME & CONFLICT RULES (Sections 6, 7, 10, 13) ---
    def parse_datetime(self, date_str, time_str):
        return datetime.strptime(f"{date_str} {time_str}", "%d-%m-%Y %I:%M %p")

    def calculate_booking_duration(self, date_str, start_time, end_time):
        start_dt = self.parse_datetime(date_str, start_time)
        end_dt = self.parse_datetime(date_str, end_time)
        return (end_dt - start_dt).total_seconds() / 3600.0

    def validate_booking_time(self, date_str, start_time, end_time, max_hours=4):
        try:
            start_dt = self.parse_datetime(date_str, start_time)
            end_dt = self.parse_datetime(date_str, end_time)
        except ValueError:
            return False, "Invalid format. Use DD-MM-YYYY and HH:MM AM/PM."

        if start_dt < datetime.now():
            return False, "Booking date/time cannot be in the past."
        if start_dt >= end_dt:
            return False, "Start time must be before end time."
        if self.calculate_booking_duration(date_str, start_time, end_time) > max_hours:
            return False, f"Booking duration exceeds {max_hours} hours limit."
        return True, "Valid"

    def check_booking_conflict(self, user_id, resource_id, date_str, start_time, end_time):
        new_start = self.parse_datetime(date_str, start_time)
        new_end = self.parse_datetime(date_str, end_time)

        for b in self.bookings:
            if b["status"] in ["Confirmed", "Pending"] and b["booking_date"] == date_str:
                existing_start = self.parse_datetime(b["booking_date"], b["start_time"])
                existing_end = self.parse_datetime(b["booking_date"], b["end_time"])

                # Overlap condition: (StartA < EndB) and (EndA > StartB)
                if new_start < existing_end and new_end > existing_start:
                    if b["resource_id"] == resource_id:
                        return True, "Conflict: Resource already booked for this time slot."
                    if b["user_id"] == user_id:
                        return True, "Conflict: User already has an overlapping booking."
        return False, "No Conflict"

    def check_booking_status(self, resource_available, conflict, valid_data):
        if not valid_data:
            return "Invalid"
        elif conflict:
            return "Conflict"
        elif resource_available:
            return "Confirmed"
        else:
            return "Pending"

    def book_resource(self, booking_id, user_id, resource_id, date_str, start_time, end_time, purpose):
        user_exists = any(u["user_id"] == user_id for u in self.users)
        resource = self.search_resource_recursively(self.resources, 0, resource_id)

        if not user_exists or not resource:
            return "Invalid", "User ID or Resource ID does not exist."

        valid_time, time_msg = self.validate_booking_time(date_str, start_time, end_time)
        if not valid_time:
            return "Invalid", time_msg

        is_available = (resource["availability"] == "Available" and resource["quantity"] > 0)
        conflict, conflict_msg = self.check_booking_conflict(user_id, resource_id, date_str, start_time, end_time)

        status = self.check_booking_status(is_available, conflict, valid_time)
        if status != "Confirmed":
            return status, conflict_msg if conflict else "Resource unavailable."

        booking = Booking(booking_id, user_id, resource_id, date_str, start_time, end_time, purpose, status)
        self.bookings.append(booking.to_dict())

        # Increment booking count for Lambda sorting
        resource["booking_count"] = resource.get("booking_count", 0) + 1
        self.save_bookings_to_file()
        self.save_resources_to_file()
        return "Confirmed", f"Booking {booking_id} confirmed!"

    def cancel_booking(self, booking_id):
        for b in self.bookings:
            if b["booking_id"] == booking_id:
                b["status"] = "Cancelled"
                res = self.search_resource_recursively(self.resources, 0, b["resource_id"])
                if res:
                    res["availability"] = "Available"
                with open("cancelled_bookings.txt", "a") as f:
                    f.write(str(b) + "\n")
                self.save_bookings_to_file()
                self.save_resources_to_file()
                return True, f"Booking {booking_id} cancelled."
        return False, "Booking ID not found."

    def display_user_bookings(self, user_id):
        return [b for b in self.bookings if b["user_id"] == user_id]

    def update_booking_status(self, booking_id, new_status):
        for b in self.bookings:
            if b["booking_id"] == booking_id:
                b["status"] = new_status
                self.save_bookings_to_file()
                return True, f"Status updated to {new_status}."
        return False, "Booking not found."

    # --- LAMBDA SORTING (Section 12) ---
    def get_sorted_resources_by_popularity(self):
        return sorted(self.resources, key=lambda r: r.get("booking_count", 0), reverse=True)

    def get_sorted_bookings_by_date(self):
        return sorted(self.bookings, key=lambda b: b["booking_date"])