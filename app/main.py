from typing import List, Optional
from fastapi import FastAPI, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from . import models, schemas
from .database import engine, get_db

models.Base.metadata.create_all(bind=engine)
app = FastAPI(title="Employee Management API")

@app.post("/employees", response_model=schemas.EmployeeResponse, status_code=status.HTTP_201_CREATED)
def create_employee(employee: schemas.EmployeeCreate, db: Session = Depends(get_db)):
    existing = db.query(models.Employee).filter(models.Employee.email == employee.email).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An employee with this email already exists."
        )
    new_emp = models.Employee(**employee.model_dump())
    db.add(new_emp)
    db.commit()
    db.refresh(new_emp)
    return new_emp

@app.get("/employees", response_model=List[schemas.EmployeeResponse])
def list_employees(
    department: Optional[str] = Query(None, description="Filter by department"),
    min_salary: Optional[float] = Query(None, ge=0, description="Minimum salary filter"),
    skip: int = Query(0, ge=0, description="Pagination offset"),
    limit: int = Query(10, ge=1, le=100, description="Max records to return"),
    db: Session = Depends(get_db)
):
    query = db.query(models.Employee)
    if department:
        query = query.filter(models.Employee.department.ilike(department))
    if min_salary is not None:
        query = query.filter(models.Employee.salary >= min_salary)
    return query.offset(skip).limit(limit).all()

@app.get("/employees/{emp_id}", response_model=schemas.EmployeeResponse)
def get_employee(emp_id: int, db: Session = Depends(get_db)):
    emp = db.query(models.Employee).filter(models.Employee.id == emp_id).first()
    if not emp:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Employee with ID {emp_id} not found."
        )
    return emp


@app.delete("/employees/{emp_id}",status_code=status.HTTP_204_NO_CONTENT)
def delete_employee(emp_id:int, db: Session = Depends(get_db)):
    emp = db.query(models.Employee).filter(models.Employee.id == emp_id).first()
    if not emp:
        raise HTTPException(
            status_code=status.HTTP_204_NO_CONTENT,
            detail = f"Employee with ID {emp_id} not found"
        )
    db.delete(emp)
    db.commit()
    return None

@app.put("/employees/{emp_id}",response_model=schemas.EmployeeResponse)
def update_employees(emp_id:int, updated_data:schemas.EmployeeCreate, db:Session = Depends(get_db)):
    emp = db.query(models.Employee).filter(models.Employee.id == emp_id).first()
    if not emp:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Employee with ID {emp_id} not found"
        )
    if updated_data.email != emp.email:
        email_taken = db.query(models.Employee).filter(models.Employee.email == updated_data.email).first()
        if email_taken:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Another employee already uses this email"
            )
    for key , value in updated_data.model_dump().items():
        setattr(emp,key,value)

    db.commit()
    db.refresh()
    return emp      
    