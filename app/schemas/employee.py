from pydantic import BaseModel, EmailStr, Field
from datetime import datetime
from typing import Optional, List, ForwardRef


class EmployeeBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    email: EmailStr
    department: str = Field(..., min_length=1, max_length=100)
    position: str = Field(..., min_length=1, max_length=100)
    project: Optional[str] = Field(None, max_length=100)
    manager_id: Optional[int] = None


class EmployeeCreate(EmployeeBase):
    pass


class EmployeeUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    email: Optional[EmailStr] = None
    department: Optional[str] = Field(None, min_length=1, max_length=100)
    position: Optional[str] = Field(None, min_length=1, max_length=100)
    project: Optional[str] = Field(None, max_length=100)
    manager_id: Optional[int] = None


class EmployeeResponse(EmployeeBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    manager: Optional["EmployeeBasicInfo"] = None
    subordinates: List["EmployeeBasicInfo"] = []

    model_config = {"from_attributes": True}


class EmployeeList(BaseModel):
    id: int
    name: str
    email: str
    department: str
    position: str
    project: Optional[str] = None
    manager_id: Optional[int] = None
    created_at: datetime

    model_config = {"from_attributes": True}


class EmployeeBasicInfo(BaseModel):
    """Basic employee info for relationships to avoid circular references"""
    id: int
    name: str
    email: str
    position: str
    department: str

    model_config = {"from_attributes": True}
