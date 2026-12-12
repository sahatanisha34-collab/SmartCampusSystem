# Smart Campus Resource Sharing and Booking System

## 📌 Project Overview

The **Smart Campus Resource Sharing and Booking System** is a Python-based desktop application developed using Tkinter. It helps manage and organize campus resources by allowing users to register, search for resources, check availability, book resources, and manage their bookings.

The system supports different types of campus resources, including equipment, rooms, and sports resources. It also provides statistical analysis and graphical reports to help understand resource usage.

## ✨ Features

- **Resource Management:** Add and display campus resources.
- **User Registration:** Register and manage users.
- **Resource Search:** Search for resources using resource details.
- **Booking Management:** Book campus resources by specifying booking dates, times, and quantities.
- **Availability Checking:** Check whether a resource is available for a particular time slot.
- **Conflict Detection:** Prevent conflicting bookings.
- **Booking Cancellation:** Cancel existing bookings.
- **Booking Records:** View and manage booking information.
- **Report Generation:** Generate resource usage reports.
- **Daily and Monthly Reports:** Generate reports for specific dates and months.
- **Statistical Analysis:** Calculate booking statistics using NumPy and SciPy.
- **Data Visualization:** Generate graphs using Matplotlib.
- **File Handling:** Store and retrieve project data using text files.

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| Tkinter | Graphical User Interface |
| NumPy | Numerical calculations |
| SciPy | Statistical analysis |
| Matplotlib | Data visualization |
| File Handling | Data storage and retrieval |
| Object-Oriented Programming | Code organization and resource modeling |

## 📂 Project Structure

```text
SmartCampusSystem/
│
├── main_gui.py
├── manager.py
├── models.py
├── analytics.py
├── seed_data.py
│
├── resources.txt
├── users.txt
├── bookings.txt
├── cancelled_bookings.txt
├── resource_reports.txt
│
├── requirements.txt
└── README.md
```

## ⚙️ Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/sahatanisha34-collab/SmartCampusSystem.git
```

### 2. Navigate to the Project Directory

```bash
cd SmartCampusSystem
```

### 3. Install Required Libraries

```bash
pip install -r requirements.txt
```

### 4. Run the Application

```bash
python main_gui.py
```

## 📊 Reports and Analytics

The application provides statistical information and graphical representations of campus resource usage.

The analytics module uses:

- NumPy for booking duration and numerical calculations.
- SciPy for statistical calculations.
- Matplotlib for graphical visualization.

It supports resource-wise, location-wise, daily booking, booking status, and booking duration graphs.

## 💾 Data Storage

The application uses text files to store and retrieve:

- Resource information
- User information
- Booking records
- Cancelled booking records
- Generated reports

This allows the application to maintain records between executions.

## 🎯 Project Objective

The main objective of this project is to develop a simple and organized campus resource management system that improves resource utilization, reduces booking conflicts, and makes campus resource sharing easier.

## 👩‍💻 Developer

**Developed as an academic project**

**Project Name:** Smart Campus Resource Sharing and Booking System

**Programming Language:** Python