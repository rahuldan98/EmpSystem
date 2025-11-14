from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()

class Employee(BaseModel):
    id: int
    name: str
    age: int
    department: str
    salary: float

# In-memory DB
employees = {}

@app.get("/")
def home():
    return {"message": "Employee Service Running"}

@app.post("/employee")
def add_employee(emp: Employee):
    employees[emp.id] = emp
    return {"message": "Employee added", "employee": emp}

@app.get("/employee/{emp_id}")
def get_employee(emp_id: int):
    if emp_id not in employees:
        return {"error": "Employee not found"}
    return employees[emp_id]
