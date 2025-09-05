"""
Pytest configuration and fixtures for the Employee Productivity Tracker tests.
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.database import get_db, Base
from app.models.employee import Employee
from app.models.task import Task


# Test database URL - using SQLite in memory for fast tests
SQLALCHEMY_TEST_DATABASE_URL = "sqlite:///:memory:"

# Create test engine with special configuration for SQLite
test_engine = create_engine(
    SQLALCHEMY_TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)

TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)


def override_get_db():
    """Override the get_db dependency for testing."""
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()


@pytest.fixture(scope="function")
def db_session():
    """Create a fresh database session for each test."""
    # Create all tables
    Base.metadata.create_all(bind=test_engine)
    
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        # Drop all tables after test
        Base.metadata.drop_all(bind=test_engine)


@pytest.fixture(scope="function")
def client(db_session):
    """Create a test client with dependency override."""
    app.dependency_overrides[get_db] = override_get_db
    
    with TestClient(app) as test_client:
        yield test_client
    
    # Clean up
    app.dependency_overrides.clear()


@pytest.fixture
def sample_employee_data():
    """Sample employee data for testing."""
    return {
        "name": "John Doe",
        "email": "john.doe@company.com",
        "department": "Engineering",
        "position": "Software Developer",
        "project": "Authentication System"
    }


@pytest.fixture
def sample_task_data():
    """Sample task data for testing."""
    return {
        "title": "Implement user authentication",
        "description": "Add JWT-based authentication to the API",
        "priority": "HIGH",
        "employee_id": 1,
        "hours_worked": 0.0,
        "estimated_hours": 8.0
    }


@pytest.fixture
def create_employee(db_session, sample_employee_data):
    """Create a sample employee in the database."""
    employee = Employee(**sample_employee_data)
    db_session.add(employee)
    db_session.commit()
    db_session.refresh(employee)
    return employee


@pytest.fixture
def create_task(db_session, create_employee, sample_task_data):
    """Create a sample task in the database."""
    task_data = sample_task_data.copy()
    task_data["employee_id"] = create_employee.id
    
    task = Task(**task_data)
    db_session.add(task)
    db_session.commit()
    db_session.refresh(task)
    return task
