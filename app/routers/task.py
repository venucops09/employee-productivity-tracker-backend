from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from sqlalchemy.sql import func
from typing import List
from datetime import datetime
from ..database import get_db
from ..models.task import Task, TaskStatus
from ..models.employee import Employee
from ..schemas.task import TaskCreate, TaskUpdate, TaskResponse, TaskList

router = APIRouter(
    prefix="/tasks",
    tags=["tasks"]
)


@router.post("/", response_model=TaskResponse, status_code=status.HTTP_201_CREATED)
def create_task(task: TaskCreate, db: Session = Depends(get_db)):
    """Assign/create a new task"""
    # Check if employee exists
    employee = db.query(Employee).filter(Employee.id == task.employee_id).first()
    if not employee:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Employee not found"
        )
    
    db_task = Task(**task.model_dump())
    db.add(db_task)
    db.commit()
    db.refresh(db_task)
    return db_task


@router.get("/", response_model=List[TaskList])
def list_tasks(
    skip: int = 0, 
    limit: int = 100, 
    employee_id: int = None,
    status_filter: str = None,
    db: Session = Depends(get_db)
):
    """List all tasks with optional filters"""
    query = db.query(Task)
    
    if employee_id:
        query = query.filter(Task.employee_id == employee_id)
    
    if status_filter:
        query = query.filter(Task.status == status_filter)
    
    tasks = query.offset(skip).limit(limit).all()
    return tasks


@router.get("/{task_id}", response_model=TaskResponse)
def get_task(task_id: int, db: Session = Depends(get_db)):
    """Get task by ID"""
    task = db.query(Task).filter(Task.id == task_id).first()
    if task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )
    return task


@router.put("/{task_id}", response_model=TaskResponse)
def update_task(
    task_id: int, 
    task_update: TaskUpdate, 
    db: Session = Depends(get_db)
):
    """Update task status and other details"""
    task = db.query(Task).filter(Task.id == task_id).first()
    if task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )
    
    # Check if employee exists when updating employee_id
    if task_update.employee_id:
        employee = db.query(Employee).filter(Employee.id == task_update.employee_id).first()
        if not employee:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Employee not found"
            )
    
    # Update only provided fields
    update_data = task_update.model_dump(exclude_unset=True)
    
    # Handle completed_at timestamp when status changes to completed
    if "status" in update_data:
        if update_data["status"] == "COMPLETED" and task.status.value != "COMPLETED":
            update_data["completed_at"] = datetime.utcnow()
        elif update_data["status"] != "COMPLETED":
            update_data["completed_at"] = None
    
    for field, value in update_data.items():
        setattr(task, field, value)
    
    db.commit()
    db.refresh(task)
    return task


class HoursUpdate(BaseModel):
    hours_to_add: float = Field(..., ge=0)

@router.put("/{task_id}/hours", response_model=TaskResponse)
def add_hours_to_task(
    task_id: int, 
    hours_update: HoursUpdate,
    db: Session = Depends(get_db)
):
    """Add hours worked to a task"""
    task = db.query(Task).filter(Task.id == task_id).first()
    if task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )
    
    task.hours_worked += hours_update.hours_to_add
    db.commit()
    db.refresh(task)
    return task


@router.get("/employee/{employee_id}/hours-summary")
def get_employee_hours_summary(employee_id: int, db: Session = Depends(get_db)):
    """Get total hours worked by an employee across all tasks"""
    employee = db.query(Employee).filter(Employee.id == employee_id).first()
    if not employee:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Employee not found"
        )
    
    tasks = db.query(Task).filter(Task.employee_id == employee_id).all()
    
    total_hours = sum(task.hours_worked for task in tasks)
    total_estimated = sum(task.estimated_hours or 0 for task in tasks)
    
    completed_tasks = [task for task in tasks if task.status == TaskStatus.COMPLETED]
    completed_hours = sum(task.hours_worked for task in completed_tasks)
    
    return {
        "employee_id": employee_id,
        "employee_name": employee.name,
        "total_hours_worked": total_hours,
        "total_estimated_hours": total_estimated,
        "completed_hours": completed_hours,
        "total_tasks": len(tasks),
        "completed_tasks": len(completed_tasks)
    }


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(task_id: int, db: Session = Depends(get_db)):
    """Delete task"""
    task = db.query(Task).filter(Task.id == task_id).first()
    if task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )
    
    db.delete(task)
    db.commit()
    return None
