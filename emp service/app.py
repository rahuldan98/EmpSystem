import os
from typing import Optional, List, Dict, Any

import psycopg2
from psycopg2.extras import RealDictCursor
from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel

app = FastAPI(title="Employee Service (Postgres)")

# -----------------------------
# DB config from environment
# -----------------------------
DB_HOST = os.getenv("DB_HOST", "postgres")
DB_PORT = os.getenv("DB_PORT", "5432")
DB_USER = os.getenv("DB_USER", "admin")
DB_PASSWORD = os.getenv("DB_PASSWORD", "admin123")
DB_NAME = os.getenv("DB_NAME", "employee_db")


def get_connection():
    """Create and return a new DB connection."""
    try:
        return psycopg2.connect(
            host=DB_HOST,
            port=DB_PORT,
            user=DB_USER,
            password=DB_PASSWORD,
            dbname=DB_NAME,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Database connection failed: {e}")


# -----------------------------
# Models
# -----------------------------
class EmployeeIn(BaseModel):
    name: str
    department: Optional[str] = None
    salary: float


class EmployeeUpdate(BaseModel):
    name: Optional[str] = None
    department: Optional[str] = None
    salary: Optional[float] = None


class EmployeeOut(EmployeeIn):
    id: int


# -----------------------------
# Init DB (create table if missing)
# -----------------------------
def init_db():
    sql = """
    CREATE TABLE IF NOT EXISTS employee (
        id SERIAL PRIMARY KEY,
        name VARCHAR(100) NOT NULL,
        department VARCHAR(100),
        salary NUMERIC(12,2) NOT NULL
    );
    """
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(sql)
    conn.commit()
    cur.close()
    conn.close()


init_db()


# -----------------------------
# Helpers
# -----------------------------
def row_to_employee(row: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "id": row["id"],
        "name": row["name"],
        "department": row["department"],
        "salary": float(row["salary"]),
    }


# -----------------------------
# CRUD Endpoints
# -----------------------------

# CREATE
@app.post("/employee", response_model=EmployeeOut, status_code=status.HTTP_201_CREATED)
def create_employee(emp_in: EmployeeIn):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO employee (name, department, salary) VALUES (%s, %s, %s) RETURNING id, name, department, salary",
        (emp_in.name, emp_in.department, emp_in.salary),
    )
    row = cur.fetchone()
    conn.commit()
    cur.close()
    conn.close()
    return row_to_employee(dict(zip(["id", "name", "department", "salary"], row)))


# READ all
@app.get("/employee", response_model=List[EmployeeOut])
def list_employees():
    conn = get_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    cur.execute("SELECT id, name, department, salary FROM employee ORDER BY id")
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return [row_to_employee(r) for r in rows]


# READ single
@app.get("/employee/{emp_id}", response_model=EmployeeOut)
def get_employee(emp_id: int):
    conn = get_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    cur.execute("SELECT id, name, department, salary FROM employee WHERE id = %s", (emp_id,))
    row = cur.fetchone()
    cur.close()
    conn.close()
    if not row:
        raise HTTPException(status_code=404, detail="Employee not found")
    return row_to_employee(row)


# UPDATE (partial allowed)
@app.put("/employee/{emp_id}", response_model=EmployeeOut)
def update_employee(emp_id: int, emp_in: EmployeeUpdate):
    conn = get_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    # fetch existing employee
    cur.execute("SELECT * FROM employee WHERE id = %s", (emp_id,))
    existing = cur.fetchone()
    if not existing:
        cur.close()
        conn.close()
        raise HTTPException(status_code=404, detail="Employee not found")

    # Prepare updated values
    name = emp_in.name if emp_in.name is not None else existing["name"]
    department = emp_in.department if emp_in.department is not None else existing["department"]
    salary = emp_in.salary if emp_in.salary is not None else existing["salary"]

    cur.execute(
        "UPDATE employee SET name=%s, department=%s, salary=%s WHERE id=%s RETURNING id, name, department, salary",
        (name, department, salary, emp_id),
    )
    row = cur.fetchone()
    conn.commit()
    cur.close()
    conn.close()
    return row_to_employee(row)


# DELETE
@app.delete("/employee/{emp_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_employee(emp_id: int):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM employee WHERE id = %s RETURNING id", (emp_id,))
    deleted = cur.fetchone()
    conn.commit()
    cur.close()
    conn.close()
    if not deleted:
        raise HTTPException(status_code=404, detail="Employee not found")
    return


# Health check
@app.get("/health")
def health():
    return {"status": "ok"}
