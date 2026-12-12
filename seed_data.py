import os
from manager import BookingManager
from analytics import ReportGenerator


def populate_minimum_dataset():
    # Clear old txt files for a clean dataset
    for fname in ["resources.txt", "users.txt", "bookings.txt", "cancelled_bookings.txt", "resource_reports.txt"]:
        if os.path.exists(fname):
            os.remove(fname)

    mgr = BookingManager()
    rep = ReportGenerator(mgr)

    # 1. Add 20 Resources across 8 Categories and 10 Campus Locations (Section 19)
    sample_resources = [
        ("RES001", "Epson Projector", "Electronic Equipment", "Room 406", 2, "Good"),
        ("RES002", "Dell Latitude Laptop", "Computing", "IT Lab 1", 5, "Good"),
        ("RES003", "Wireless Microphone", "Audio Equipment", "Auditorium", 4, "Good"),
        ("RES004", "Canon DSLR Camera", "Media Gear", "Media Room", 2, "Good"),
        ("RES005", "JBL PA Speaker", "Audio Equipment", "Seminar Hall A", 2, "Good"),
        ("RES006", "Main Seminar Hall", "Seminar Hall", "Block A Ground", 1, "150"),
        ("RES007", "Smart Classroom 101", "Classroom", "Room 101", 1, "60"),
        ("RES008", "AI Computer Lab", "Computer Laboratory", "Lab Block 2", 1, "40"),
        ("RES009", "Magnetic Whiteboard", "Stationery", "Room 204", 3, "Good"),
        ("RES010", "Heavy Duty Extension Board", "Electrical", "Room 305", 6, "Good"),
        ("RES011", "Cricket & Football Kit", "Sports", "Sports Complex", 3, "Good"),
        ("RES012", "Manfrotto Tripod", "Media Gear", "Media Room", 3, "Good"),
        ("RES013", "Smart Podium", "Electronic Equipment", "Seminar Hall B", 1, "Good"),
        ("RES014", "MacBook Pro", "Computing", "IT Lab 2", 2, "Good"),
        ("RES015", "Conference Room B", "Classroom", "Admin Block", 1, "30"),
        ("RES016", "Badminton Kit", "Sports", "Sports Complex", 4, "Good"),
        ("RES017", "Sony Handycam", "Media Gear", "Room 406", 2, "Good"),
        ("RES018", "Laser Pointer & Clicker", "Electronic Equipment", "Room 101", 5, "Good"),
        ("RES019", "Networking Lab", "Computer Laboratory", "Lab Block 3", 1, "35"),
        ("RES020", "Portable Projector Screen", "Electronic Equipment", "Seminar Hall A", 2, "Good"),
    ]
    for r in sample_resources:
        mgr.add_resource(*r)

    # 2. Register 30 Users (Section 19)
    for i in range(1, 31):
        uid = f"U{i:03d}"
        utype = "Student" if i <= 25 else "Teacher"
        sem = (i % 6) + 1 if utype == "Student" else 0
        mgr.register_user(
            uid, f"Campus User {i}", utype, "Computer Applications",
            sem, f"user{i}@campus.edu", f"9876543{i:03d}"
        )
    # 3. Create 40 Valid Bookings

    time_slots = [
        ("09:00 AM", "10:00 AM"),
        ("10:30 AM", "12:30 PM"),
        ("01:00 PM", "03:00 PM"),
        ("03:30 PM", "05:30 PM"),
    ]

    for i in range(1, 41):

        bid = f"B{i:03d}"
        uid = f"U{((i - 1) % 30) + 1:03d}"

        resource_number = ((i - 1) % 20) + 1
        rid = f"RES{resource_number:03d}"

        occurrence = (i - 1) // 20
        day = 15 + ((resource_number - 1) % 10) + (occurrence * 5)

        date_str = f"{day:02d}-12-2026"

        start_t, end_t = time_slots[(i - 1) % 4]

        status, message = mgr.book_resource(
            bid, uid, rid, date_str,
            start_t, end_t, f"Academic Session {i}"
        )

        print(f"{bid}: {status} - {message}")

    # 4. Cancel 5 Bookings

    for b_id in ["B001", "B002", "B003", "B004", "B005"]:
        mgr.cancel_booking(b_id)

    # 5. Mark 5 Bookings as Completed

    for b_id in ["B006", "B007", "B008", "B009", "B010"]:
        mgr.update_booking_status(b_id, "Completed")

    # 6. Test 5 Conflicting Booking Attempts

    print("--- Testing 5 Conflicting Bookings ---")

    for i in range(11, 16):
        day = (i % 10) + 15
        date_str = f"{day:02d}-12-2026"

        start_t, end_t = time_slots[i % 4]
        rid = f"RES{(i % 20) + 1:03d}"

        status, msg = mgr.book_resource(
            f"CONF{i}", "U029", rid, date_str,
            start_t, end_t, "Conflict Test"
        )

        print(f"Attempt CONF{i}: {status} -> {msg}")

    # 7. Test 5 Invalid Booking Attempts

    print("\n--- Testing 5 Invalid Bookings ---")

    invalid_cases = [
        ("INV1", "U001", "RES001", "10-01-2025", "10:00 AM", "11:00 AM", "Past Date"),
        ("INV2", "U002", "RES002", "20-12-2026", "02:00 PM", "01:00 PM", "Start > End"),
        ("INV3", "U003", "RES003", "20-12-2026", "09:00 AM", "04:00 PM", "Exceeds Max Hours"),
        ("INV4", "U999", "RES001", "20-12-2026", "10:00 AM", "11:00 AM", "Unknown User"),
        ("INV5", "U001", "RES999", "20-12-2026", "10:00 AM", "11:00 AM", "Unknown Resource"),
    ]

    for case in invalid_cases:
        status, msg = mgr.book_resource(*case)
        print(f"Attempt {case[0]}: {status} -> {msg}")

    # 8. Generate 10 Reports

    for _ in range(10):
        rep.generate_resource_report()

    print("\nDataset successfully generated! Now run: python main_gui.py")


if __name__ == "__main__":
    populate_minimum_dataset()