"""
Tests for Employee model and endpoints.
"""

import pytest
from fastapi import status
from app.models.employee import Employee


class TestEmployeeModel:
    """Test the Employee SQLAlchemy model."""
    
    def test_create_employee(self, db_session, sample_employee_data):
        """Test creating an employee in the database."""
        employee = Employee(**sample_employee_data)
        db_session.add(employee)
        db_session.commit()
        db_session.refresh(employee)
        
        assert employee.id is not None
        assert employee.name == sample_employee_data["name"]
        assert employee.email == sample_employee_data["email"]
        assert employee.department == sample_employee_data["department"]
        assert employee.position == sample_employee_data["position"]
        assert employee.salary == sample_employee_data["salary"]
        assert employee.hire_date is not None
        assert employee.created_at is not None

    def test_employee_string_representation(self, db_session, sample_employee_data):
        """Test employee model string representation."""
        employee = Employee(**sample_employee_data)
        db_session.add(employee)
        db_session.commit()
        
        # The model doesn't have __str__ defined, so it will use default
        assert "Employee" in str(employee)


class TestEmployeeEndpoints:
    """Test Employee API endpoints."""
    
    def test_create_employee_success(self, client, sample_employee_data):
        """Test successful employee creation."""
        response = client.post("/employees/", json=sample_employee_data)
        
        assert response.status_code == status.HTTP_201_CREATED
        data = response.json()
        assert data["name"] == sample_employee_data["name"]
        assert data["email"] == sample_employee_data["email"]
        assert data["department"] == sample_employee_data["department"]
        assert data["position"] == sample_employee_data["position"]
        assert data["salary"] == sample_employee_data["salary"]
        assert "id" in data
        assert "hire_date" in data
        assert "created_at" in data

    def test_create_employee_duplicate_email(self, client, sample_employee_data):
        """Test creating employee with duplicate email fails."""
        # Create first employee
        client.post("/employees/", json=sample_employee_data)
        
        # Try to create another with same email
        response = client.post("/employees/", json=sample_employee_data)
        
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert "Email already registered" in response.json()["detail"]

    def test_create_employee_invalid_data(self, client):
        """Test creating employee with invalid data."""
        invalid_data = {
            "name": "",  # Empty name
            "email": "invalid-email",  # Invalid email format
            "department": "Engineering",
            "position": "Developer"
        }
        
        response = client.post("/employees/", json=invalid_data)
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

    def test_get_all_employees_empty(self, client):
        """Test getting all employees when none exist."""
        response = client.get("/employees/")
        
        assert response.status_code == status.HTTP_200_OK
        assert response.json() == []

    def test_get_all_employees_with_data(self, client, sample_employee_data):
        """Test getting all employees with data."""
        # Create an employee first
        client.post("/employees/", json=sample_employee_data)
        
        response = client.get("/employees/")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert len(data) == 1
        assert data[0]["name"] == sample_employee_data["name"]
        assert data[0]["email"] == sample_employee_data["email"]

    def test_get_employees_with_pagination(self, client):
        """Test employee pagination."""
        # Create multiple employees
        for i in range(5):
            employee_data = {
                "name": f"Employee {i}",
                "email": f"employee{i}@company.com",
                "department": "Engineering",
                "position": "Developer"
            }
            client.post("/employees/", json=employee_data)
        
        # Test pagination
        response = client.get("/employees/?skip=2&limit=2")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert len(data) == 2

    def test_get_employee_by_id_success(self, client, sample_employee_data):
        """Test getting employee by ID successfully."""
        # Create employee
        create_response = client.post("/employees/", json=sample_employee_data)
        employee_id = create_response.json()["id"]
        
        # Get employee by ID
        response = client.get(f"/employees/{employee_id}")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["id"] == employee_id
        assert data["name"] == sample_employee_data["name"]
        assert data["email"] == sample_employee_data["email"]

    def test_get_employee_by_id_not_found(self, client):
        """Test getting non-existent employee returns 404."""
        response = client.get("/employees/999")
        
        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert "Employee not found" in response.json()["detail"]

    def test_update_employee_success(self, client, sample_employee_data):
        """Test successful employee update."""
        # Create employee
        create_response = client.post("/employees/", json=sample_employee_data)
        employee_id = create_response.json()["id"]
        
        # Update employee
        update_data = {
            "name": "Jane Smith",
            "position": "Senior Developer",
            "salary": 85000.0
        }
        
        response = client.put(f"/employees/{employee_id}", json=update_data)
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["name"] == update_data["name"]
        assert data["position"] == update_data["position"]
        assert data["salary"] == update_data["salary"]
        # Email and department should remain unchanged
        assert data["email"] == sample_employee_data["email"]
        assert data["department"] == sample_employee_data["department"]

    def test_update_employee_not_found(self, client):
        """Test updating non-existent employee returns 404."""
        update_data = {"name": "Updated Name"}
        response = client.put("/employees/999", json=update_data)
        
        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert "Employee not found" in response.json()["detail"]

    def test_update_employee_duplicate_email(self, client, sample_employee_data):
        """Test updating employee with duplicate email fails."""
        # Create first employee
        client.post("/employees/", json=sample_employee_data)
        
        # Create second employee
        second_employee_data = {
            "name": "Jane Smith",
            "email": "jane.smith@company.com",
            "department": "Marketing",
            "position": "Manager"
        }
        create_response = client.post("/employees/", json=second_employee_data)
        employee_id = create_response.json()["id"]
        
        # Try to update second employee with first employee's email
        update_data = {"email": sample_employee_data["email"]}
        response = client.put(f"/employees/{employee_id}", json=update_data)
        
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert "Email already registered" in response.json()["detail"]

    def test_delete_employee_success(self, client, sample_employee_data):
        """Test successful employee deletion."""
        # Create employee
        create_response = client.post("/employees/", json=sample_employee_data)
        employee_id = create_response.json()["id"]
        
        # Delete employee
        response = client.delete(f"/employees/{employee_id}")
        
        assert response.status_code == status.HTTP_204_NO_CONTENT
        
        # Verify employee is deleted
        get_response = client.get(f"/employees/{employee_id}")
        assert get_response.status_code == status.HTTP_404_NOT_FOUND

    def test_delete_employee_not_found(self, client):
        """Test deleting non-existent employee returns 404."""
        response = client.delete("/employees/999")
        
        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert "Employee not found" in response.json()["detail"]

    def test_delete_employee_with_tasks(self, client, sample_employee_data):
        """Test deleting employee with associated tasks."""
        # Create employee
        create_response = client.post("/employees/", json=sample_employee_data)
        employee_id = create_response.json()["id"]
        
        # Create task for employee
        task_data = {
            "title": "Test Task",
            "description": "Test task description",
            "employee_id": employee_id,
            "priority": "MEDIUM"
        }
        client.post("/tasks/", json=task_data)
        
        # Delete employee (should cascade delete tasks due to relationship)
        response = client.delete(f"/employees/{employee_id}")
        assert response.status_code == status.HTTP_204_NO_CONTENT
