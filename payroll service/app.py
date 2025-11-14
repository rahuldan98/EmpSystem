from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()

class Payroll(BaseModel):
    emp_id: int
    base_salary: float
    bonus: float
    tax_percent: float

@app.get("/")
def home():
    return {"message": "Payroll Service Running"}

@app.post("/salary")
def calculate_salary(data: Payroll):
    gross = data.base_salary + data.bonus
    tax = gross * (data.tax_percent / 100)
    net = gross - tax

    return {
        "employee_id": data.emp_id,
        "gross_salary": gross,
        "tax_deducted": tax,
        "net_salary": net
    }
