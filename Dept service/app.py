from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()

class Department(BaseModel):
    id: int
    name: str
    manager: str

departments = {}

@app.get("/")
def home():
    return {"message": "Department Service Running"}

@app.post("/department")
def add_department(dept: Department):
    departments[dept.id] = dept
    return {"message": "Department added", "department": dept}

@app.get("/department/{dept_id}")
def get_department(dept_id: int):
    if dept_id not in departments:
        return {"error": "Department not found"}
    return departments[dept_id]
