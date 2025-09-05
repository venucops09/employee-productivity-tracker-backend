from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from ..database import Base


class Employee(Base):
    __tablename__ = "employees"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    email = Column(String(100), unique=True, index=True, nullable=False)
    department = Column(String(100), nullable=False)
    position = Column(String(100), nullable=False)
    project = Column(String(100), nullable=True)  # Current project assignment
    manager_id = Column(Integer, ForeignKey("employees.id"), nullable=True)  # Self-referencing FK
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Self-referencing relationship for manager-employee hierarchy
    manager = relationship("Employee", remote_side=[id], back_populates="subordinates")
    subordinates = relationship("Employee", back_populates="manager", cascade="all, delete-orphan")
    
    # Relationship with tasks
    tasks = relationship("Task", back_populates="employee", cascade="all, delete-orphan") 