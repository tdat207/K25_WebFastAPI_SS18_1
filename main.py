from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.orm import Session
from database import engine, Base, get_db
from models import department_model, employee_model
from models.department_model import Department
from models.employee_model import Employee
import schemas

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Department Employee API")

@app.post("/departments", response_model=schemas.DepartmentDetailResponse)
def create_department(data: schemas.DepartmentCreate, db: Session = Depends(get_db)):
    department = Department(
        name=data.name,
        status=data.status,
        max_employees=data.max_employees
    )
    db.add(department)
    db.commit()
    db.refresh(department)
    return department

@app.get("/departments/{department_id}", response_model=schemas.DepartmentDetailResponse)
def get_department_detail(department_id: int, db: Session = Depends(get_db)):
    department = db.query(Department).filter(Department.id == department_id).first()
    if department is None:
        raise HTTPException(status_code=404, detail="Phòng ban không tồn tại")
    return department

@app.post("/employees", response_model=schemas.EmployeeResponse, status_code=status.HTTP_201_CREATED)
def create_employee(data: schemas.EmployeeCreate, db: Session = Depends(get_db)):

    department = db.query(Department).filter(Department.id == data.department_id).first()
    if department is None:
        raise HTTPException(status_code=404, detail="Phòng ban không tồn tại")

    if department.status == "INACTIVE":
        raise HTTPException(status_code=400, detail="Phòng ban đã ngừng hoạt động")

    current_count = db.query(Employee).filter(Employee.department_id == data.department_id).count()
    if current_count >= department.max_employees:
        raise HTTPException(status_code=400, detail="Phòng ban đã đủ nhân viên")
    
    duplicate_employee = db.query(Employee).filter(Employee.employee_code == data.employee_code).first()
    if duplicate_employee:
        raise HTTPException(status_code=400, detail="Mã nhân viên đã tồn tại")

    employee = Employee(
        employee_code=data.employee_code,
        full_name=data.full_name,
        department_id=data.department_id
    )
    db.add(employee)
    db.commit()
    db.refresh(employee)
    return employee