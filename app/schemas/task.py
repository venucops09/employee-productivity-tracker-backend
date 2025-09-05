from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional
from enum import Enum


class TaskStatus(str, Enum):
    PENDING = "PENDING"
    IN_PROGRESS = "IN_PROGRESS"
    COMPLETED = "COMPLETED"
    CANCELLED = "CANCELLED"


class TaskPriority(str, Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    URGENT = "URGENT"


class TaskBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = None
    priority: TaskPriority = TaskPriority.MEDIUM
    due_date: Optional[datetime] = None
    estimated_hours: Optional[float] = Field(None, ge=0)


class TaskCreate(TaskBase):
    employee_id: int
    hours_worked: Optional[float] = Field(0.0, ge=0)


class TaskUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = None
    status: Optional[TaskStatus] = None
    priority: Optional[TaskPriority] = None
    due_date: Optional[datetime] = None
    employee_id: Optional[int] = None
    hours_worked: Optional[float] = Field(None, ge=0)
    estimated_hours: Optional[float] = Field(None, ge=0)


class TaskResponse(TaskBase):
    id: int
    status: TaskStatus
    employee_id: int
    hours_worked: float
    created_at: datetime
    updated_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


class TaskList(BaseModel):
    id: int
    title: str
    status: TaskStatus
    priority: TaskPriority
    employee_id: int
    hours_worked: float
    estimated_hours: Optional[float] = None
    due_date: Optional[datetime] = None
    created_at: datetime

    model_config = {"from_attributes": True}
