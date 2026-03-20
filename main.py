
from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field
from typing import List, Optional
import math
app = FastAPI()
class NewDoctor(BaseModel):
    name: str = Field(..., min_length=2)
    specialization: str = Field(..., min_length=2)
    fee: int = Field(..., gt=0)
    experience_years: int = Field(..., gt=0)
    is_available: bool = True
# Q1 - Root
@app.get("/")
def home():
    return {"message": "Welcome to MediCare Clinic"}
# Q2 - Doctors Data
doctors = [
    {"id": 1, "name": "Dr. Ravi", "specialization": "Cardiologist", "fee": 500, "experience_years": 10, "is_available": True},
    {"id": 2, "name": "Dr. Meena", "specialization": "Dermatologist", "fee": 300, "experience_years": 8, "is_available": True},
    {"id": 3, "name": "Dr. Arun", "specialization": "Pediatrician", "fee": 400, "experience_years": 6, "is_available": False},
    {"id": 4, "name": "Dr. Kiran", "specialization": "General", "fee": 200, "experience_years": 5, "is_available": True},
    {"id": 5, "name": "Dr. Priya", "specialization": "Cardiologist", "fee": 700, "experience_years": 12, "is_available": True},
    {"id": 6, "name": "Dr. Anil", "specialization": "Dermatologist", "fee": 350, "experience_years": 7, "is_available": False},
]
# Q4 - Appointments
appointments = []
appt_counter = 1
# Q2 - GET doctors
@app.get("/doctors")
def get_doctors():
    return {
        "doctors": doctors,
        "total": len(doctors),
        "available_count": sum(d["is_available"] for d in doctors)
    }
# Q5 - Summary
@app.get("/doctors/summary")
def summary():
    spec_count = {}
    for d in doctors:
        spec = d["specialization"]
        spec_count[spec] = spec_count.get(spec, 0) + 1
    return {
        "total_doctors": len(doctors),
        "available": sum(d["is_available"] for d in doctors),
        "most_experienced": max(doctors, key=lambda x: x["experience_years"])["name"],
        "cheapest_fee": min(d["fee"] for d in doctors),
        "specialization_count": spec_count
    }

# Q4 - GET appointments
@app.get("/appointments")
def get_appointments():
    return {"appointments": appointments, "total": len(appointments)}
# Q6 - Model
class AppointmentRequest(BaseModel):
    patient_name: str = Field(..., min_length=2)
    doctor_id: int = Field(..., gt=0)
    date: str = Field(..., min_length=8)
    reason: str = Field(..., min_length=5)
    appointment_type: str = "in-person"
    senior_citizen: bool = False
# Q7 - Helpers
def find_doctor(doctor_id):
    for d in doctors:
        if d["id"] == doctor_id:
            return d
    return None
def calculate_fee(base_fee, appointment_type, senior=False):
    if appointment_type == "video":
        fee = base_fee * 0.8
    elif appointment_type == "emergency":
        fee = base_fee * 1.5
    else:
        fee = base_fee
    if senior:
        fee = fee * 0.85
    return base_fee, int(fee)
# Q8,9 - Create Appointment
@app.post("/appointments")
def create_appt(req: AppointmentRequest):
    global appt_counter
    doc = find_doctor(req.doctor_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Doctor not found")
    if not doc["is_available"]:
        raise HTTPException(status_code=400, detail="Doctor not available")
    base, final = calculate_fee(doc["fee"], req.appointment_type, req.senior_citizen)
    appt = {
        "appointment_id": appt_counter,
        "patient": req.patient_name,
        "doctor_name": doc["name"],
        "doctor_id": doc["id"],
        "date": req.date,
        "type": req.appointment_type,
        "original_fee": base,
        "final_fee": final,
        "status": "scheduled"
    }
    appointments.append(appt)
    appt_counter += 1
    doc["is_available"] = False
    return appt

@app.post("/doctors", status_code=201)
def add_doctor(doc: NewDoctor):
    # Check duplicate name
    for d in doctors:
        if d["name"].lower() == doc.name.lower():
            raise HTTPException(status_code=400, detail="Doctor already exists")
    new_doc = {
        "id": len(doctors) + 1,
        "name": doc.name,
        "specialization": doc.specialization,
        "fee": doc.fee,
        "experience_years": doc.experience_years,
        "is_available": doc.is_available
    }
    doctors.append(new_doc)
    return new_doc
@app.put("/doctors/{doctor_id}")
def update_doctor(
    doctor_id: int,
    fee: Optional[int] = None,
    is_available: Optional[bool] = None
):
    for d in doctors:
        if d["id"] == doctor_id:

            if fee is not None:
                d["fee"] = fee

            if is_available is not None:
                d["is_available"] = is_available

            return {
                "message": "Doctor updated",
                "doctor": d
            }

    raise HTTPException(status_code=404, detail="Doctor not found")
@app.delete("/doctors/{doctor_id}")
def delete_doctor(doctor_id: int):

    for d in doctors:
        if d["id"] == doctor_id:

            # Check active appointments
            for a in appointments:
                if a["doctor_id"] == doctor_id and a["status"] == "scheduled":
                    raise HTTPException(
                        status_code=400,
                        detail="Doctor has active appointments"
                    )

            doctors.remove(d)

            return {"message": "Doctor deleted successfully"}

    raise HTTPException(status_code=404, detail="Doctor not found")
# Q14 - Confirm / Cancel
@app.post("/appointments/{appointment_id}/confirm")
def confirm(appointment_id: int):
    for a in appointments:
        if a["appointment_id"] == appointment_id:
            a["status"] = "confirmed"
            return a
    raise HTTPException(404, "Not found")
@app.post("/appointments/{appointment_id}/cancel")
def cancel(appointment_id: int):
    for a in appointments:
        if a["appointment_id"] == appointment_id:
            a["status"] = "cancelled"
            doc = find_doctor(a["doctor_id"])
            if doc:
                doc["is_available"] = True
            return a
    raise HTTPException(404, "Not found")
# Q15 - Complete + Active
@app.post("/appointments/{appointment_id}/complete")
def complete(appointment_id: int):
    for a in appointments:
        if a["appointment_id"] == appointment_id:
            a["status"] = "completed"
            return a
    raise HTTPException(404, "Not found")
@app.get("/appointments/active")
def active():
    return [a for a in appointments if a["status"] in ["scheduled", "confirmed"]]
@app.get("/appointments/by-doctor/{doctor_id}")
def by_doc(doctor_id: int):
    return [a for a in appointments if a["doctor_id"] == doctor_id]
# Q16 - Search doctors
@app.get("/doctors/search")
def search_doctors(keyword: str):
    result = [
        d for d in doctors
        if keyword.lower() in d["name"].lower()
        or keyword.lower() in d["specialization"].lower()
    ]
    if not result:
        return {"message": "No doctors found for given keyword"}
    return {
        "keyword": keyword,
        "total_found": len(result),
        "doctors": result
    }
# Q17 - Sort doctors
@app.get("/doctors/sort")
def sort_doctors(sort_by: str = "fee", order: str = "asc"):
    valid_fields = ["fee", "name", "experience_years"]
    if sort_by not in valid_fields:
        raise HTTPException(400, "Invalid sort field")
    if order not in ["asc", "desc"]:
        raise HTTPException(400, "Invalid order")
    reverse = True if order == "desc" else False
    sorted_list = sorted(doctors, key=lambda x: x[sort_by], reverse=reverse)
    return {
        "sort_by": sort_by,
        "order": order,
        "data": sorted_list
    }
# Q10 - Filter doctors
@app.get("/doctors/filter")
def filter_doctors(specialization: Optional[str] = None,
                   max_fee: Optional[int] = None,
                   min_experience: Optional[int] = None,
                   is_available: Optional[bool] = None):
    result = doctors
    if specialization is not None:
        result = [d for d in result if d["specialization"].lower() == specialization]
    if max_fee is not None:
        result = [d for d in result if d["fee"] <= max_fee]
    if min_experience is not None:
        result = [d for d in result if d["experience_years"] >= min_experience]
    if is_available is not None:
        result = [d for d in result if d["is_available"] == is_available]
    return {"total_found": len(result), "doctors": result}
# Q18 - Pagination
@app.get("/doctors/page")
def paginate_doctors(page: int = 1, limit: int = 3):
    total = len(doctors)
    total_pages = math.ceil(total / limit)
    start = (page - 1) * limit
    end = start + limit
    return {
        "page": page,
        "limit": limit,
        "total": total,
        "total_pages": total_pages,
        "data": doctors[start:end]
    }
@app.get("/appointments/search")
def search_appointments(patient_name: str):
    result = [
        a for a in appointments
        if patient_name.lower() in a["patient"].lower()
    ]
    if not result:
        return {"message": "No appointments found"}
    return {
        "total_found": len(result),
        "appointments": result
    }
@app.get("/appointments/sort")
def sort_appointments(sort_by: str = "date"):
    if sort_by not in ["date", "final_fee"]:
        raise HTTPException(400, "Invalid sort field")
    sorted_list = sorted(appointments, key=lambda x: x[sort_by])
    return {
        "sorted_by": sort_by,
        "data": sorted_list
    }
@app.get("/appointments/page")
def paginate_appointments(page: int = 1, limit: int = 2):
    total = len(appointments)
    total_pages = math.ceil(total / limit)
    start = (page - 1) * limit
    end = start + limit
    return {
        "page": page,
        "total_pages": total_pages,
        "data": appointments[start:end]
    }
@app.get("/doctors/browse")
def browse_doctors(
    keyword: Optional[str] = None,
    sort_by: str = "fee",
    order: str = "asc",
    page: int = 1,
    limit: int = 4
):
    result = doctors
    # 🔍 Filter
    if keyword:
        result = [
            d for d in result
            if keyword.lower() in d["name"].lower()
            or keyword.lower() in d["specialization"].lower()
        ]
    # 🔄 Sort
    reverse = True if order == "desc" else False
    result = sorted(result, key=lambda x: x[sort_by], reverse=reverse)
    # 📄 Pagination
    total = len(result)
    total_pages = math.ceil(total / limit)
    start = (page - 1) * limit
    end = start + limit
    return {
        "keyword": keyword,
        "sort_by": sort_by,
        "order": order,
        "page": page,
        "total_pages": total_pages,
        "total_results": total,
        "data": result[start:end]
    }
# Q3 - Get doctor by ID
@app.get("/doctors/{doctor_id}")
def get_doctor(doctor_id: int):
    for d in doctors:
        if d["id"] == doctor_id:
            return d
    raise HTTPException(status_code=404, detail="Doctor not found")