class User:
    def __init__(self, user_id, name, user_type, department, semester, email, contact):
        self.user_id = user_id
        self.name = name
        self.user_type = user_type
        self.department = department
        self.semester = semester
        self.email = email
        self.contact = contact

    def to_dict(self):
        return self.__dict__


class Resource:
    def __init__(self, resource_id, name, category, location, quantity,
                 availability="Available", booking_count=0):

        self.resource_id = resource_id
        self.name = name
        self.category = category
        self.location = location
        self.quantity = int(quantity)
        self.availability = availability
        self.booking_count = int(booking_count)

    def to_dict(self):
        return self.__dict__


# Inheritance Structure (Section 16)
class Equipment(Resource):
    def __init__(self, resource_id, name, category, location, quantity,
                 condition, availability="Available", booking_count=0):

        super().__init__(
            resource_id, name, category, location,
            quantity, availability, booking_count
        )
        self.condition = condition


class Room(Resource):
    def __init__(self, resource_id, name, category, location, quantity,
                 capacity, availability="Available", booking_count=0):

        super().__init__(
            resource_id, name, category, location,
            quantity, availability, booking_count
        )
        self.capacity = capacity


class SportsResource(Resource):
    def __init__(self, resource_id, name, category, location, quantity,
                 condition, availability="Available", booking_count=0):

        super().__init__(
            resource_id, name, category, location,
            quantity, availability, booking_count
        )
        self.condition = condition


class Booking:
    def __init__(
        self, booking_id, user_id, resource_id,
        booking_date, start_time, end_time,
        purpose, status="Confirmed", quantity=1
    ):

        self.booking_id = booking_id
        self.user_id = user_id
        self.resource_id = resource_id
        self.booking_date = booking_date
        self.time_slot = (start_time, end_time)
        self.purpose = purpose
        self.status = status
        self.quantity = int(quantity)

    def to_dict(self):
        return {
            "booking_id": self.booking_id,
            "user_id": self.user_id,
            "resource_id": self.resource_id,
            "booking_date": self.booking_date,
            "start_time": self.time_slot[0],
            "end_time": self.time_slot[1],
            "purpose": self.purpose,
            "quantity": self.quantity,
            "status": self.status
        }