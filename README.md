**FastApi Project**
# 💊 Medical Appointment System 

## 📌 Project Description
This project is a backend system built using FastAPI to manage doctors and appointments.

It allows users to:
- View doctors
- Book appointments
- Manage appointment workflows
- Search, filter, sort, and paginate records

## 🚀 Features Implemented

### ✅ Day 1 (GET APIs)
- GET / → Welcome message
- GET /doctors → List all doctors
- GET /doctors/{doctor_id} → Get doctor by ID
- GET /doctors/summary → Doctors overview

### ✅ Day 2–3 (POST + Validation + Helpers)
- POST /appointments → Book appointment
- Pydantic validation implemented
- Helper functions:
  - find_doctor()
  - calculate_fee()

### ✅ Day 4 (CRUD Operations)
- POST /doctors → Add new doctor
- PUT /doctors/{doctor_id} → Update doctor
- DELETE /doctors/{doctor_id} → Delete doctor (with conditions)

### ✅ Day 5 (Multi-Step Workflow)
- POST /appointments/{id}/confirm
- POST /appointments/{id}/cancel
- POST /appointments/{id}/complete

### ✅ Day 6 (Advanced APIs)
- GET /doctors/search → Keyword search
- GET /doctors/sort → Sorting
- GET /doctors/page → Pagination
- GET /doctors/filter → Filtering
- GET /doctors/browse → Combined search + sort + pagination

## 🛠️ Technologies Used
- Python
- FastAPI
- Pydantic
- Uvicorn

## ▶️ How to Run the Project

### 1️⃣ Install dependencies
bash:
pip install -r requirements.txt

### 2️⃣ Run server
bash:
uvicorn main:app --reload

### 3️⃣ Open Swagger UI
Open in browser:
http://127.0.0.1:8000/docs
