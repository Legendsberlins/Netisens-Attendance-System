# 🧠 Smart Attendance System
A web-based platform designed to simplify and automate the process of computing student attendance for each day of every month. The system records the exact time each student signs in and makes it easy for administrators to export attendance reports directly from the Django admin panel.

## 🎯 Project Objective
This project was developed to automate attendance computation from daily registers — replacing manual Excel entry. It helps track:
- The exact time a student came in each day
- Their attendance status across the month
- Monthly summaries per student, downloadable as CSV

## 🚀 Core Features
### 👩‍🎓 Website Section
- Login which can only be performed by the admin
- Student registration with basic details (Name, Course, Address, etc.)
- Page to filter attendance records by date

### 🧑‍💼 Admin Panel Features
Accessible through the built-in Django Admin Interface, where administrators can:
- View all students and their attendance logs.
- Filter attendance by date, student, or month.
- Automatically compute total attendance for each day.
- Download a CSV report for any student for a specific month (showing date and time of arrival).
- Export entire attendance registers for Excel analysis.

## 🧩 Tech Stack
Backend: Django (Python)
Frontend: HTML, CSS, Bootstrap
Database: SQLite (or MySQL)
Admin Dashboard: Django Admin with CSV export function
