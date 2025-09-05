"""
Tests for Task model and endpoints.
"""

import pytest
from fastapi import status
from app.models.task import Task, TaskStatus, TaskPriority


class TestTaskModel:
    """Test the Task SQLAlchemy model."""
    
    def test_create_task(self, db_session, create_employee, sample_task_data):
        """Test creating a task in the database."""
        task_data = sample_task_data.copy()
        task_data["employee_id"] = create_employee.id
        
        task = Task(**task_data)
        db_session.add(task)
        db_session.commit()
        db_session.refresh(task)
        
        assert task.id is not None
        assert task.title == sample_task_data["title"]
        assert task.description == sample_task_data["description"]
        assert task.priority == TaskPriority.HIGH
        assert task.status == TaskStatus.PENDING  # Default status
        assert task.employee_id == create_employee.id
        assert task.created_at is not None
        assert task.completed_at is None

    def test_task_status_enum(self):
        """Test TaskStatus enum values."""
        assert TaskStatus.PENDING.value == "PENDING"
        assert TaskStatus.IN_PROGRESS.value == "IN_PROGRESS"
        assert TaskStatus.COMPLETED.value == "COMPLETED"
        assert TaskStatus.CANCELLED.value == "CANCELLED"

    def test_task_priority_enum(self):
        """Test TaskPriority enum values."""
        assert TaskPriority.LOW.value == "LOW"
        assert TaskPriority.MEDIUM.value == "MEDIUM"
        assert TaskPriority.HIGH.value == "HIGH"
        assert TaskPriority.URGENT.value == "URGENT"

    def test_task_employee_relationship(self, db_session, create_employee, sample_task_data):
        """Test task-employee relationship."""
        task_data = sample_task_data.copy()
        task_data["employee_id"] = create_employee.id
        
        task = Task(**task_data)
        db_session.add(task)
        db_session.commit()
        db_session.refresh(task)
        
        # Test relationship
        assert task.employee.id == create_employee.id
        assert task.employee.name == create_employee.name


class TestTaskEndpoints:
    """Test Task API endpoints."""
    
    def test_create_task_success(self, client, create_employee, sample_task_data):
        """Test successful task creation."""
        task_data = sample_task_data.copy()
        task_data["employee_id"] = create_employee.id
        
        response = client.post("/tasks/", json=task_data)
        
        assert response.status_code == status.HTTP_201_CREATED
        data = response.json()
        assert data["title"] == task_data["title"]
        assert data["description"] == task_data["description"]
        assert data["priority"] == task_data["priority"]
        assert data["employee_id"] == create_employee.id
        assert data["status"] == "PENDING"  # Default status
        assert "id" in data
        assert "created_at" in data

    def test_create_task_nonexistent_employee(self, client, sample_task_data):
        """Test creating task with non-existent employee fails."""
        task_data = sample_task_data.copy()
        task_data["employee_id"] = 999  # Non-existent employee
        
        response = client.post("/tasks/", json=task_data)
        
        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert "Employee not found" in response.json()["detail"]

    def test_create_task_invalid_data(self, client, create_employee):
        """Test creating task with invalid data."""
        invalid_data = {
            "title": "",  # Empty title
            "employee_id": create_employee.id,
            "priority": "invalid_priority"  # Invalid priority
        }
        
        response = client.post("/tasks/", json=invalid_data)
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

    def test_get_all_tasks_empty(self, client):
        """Test getting all tasks when none exist."""
        response = client.get("/tasks/")
        
        assert response.status_code == status.HTTP_200_OK
        assert response.json() == []

    def test_get_all_tasks_with_data(self, client, create_employee, sample_task_data):
        """Test getting all tasks with data."""
        task_data = sample_task_data.copy()
        task_data["employee_id"] = create_employee.id
        
        # Create a task first
        client.post("/tasks/", json=task_data)
        
        response = client.get("/tasks/")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert len(data) == 1
        assert data[0]["title"] == task_data["title"]
        assert data[0]["employee_id"] == create_employee.id

    def test_get_tasks_filtered_by_employee(self, client, create_employee):
        """Test getting tasks filtered by employee ID."""
        # Create multiple employees and tasks
        employee2_data = {
            "name": "Jane Smith",
            "email": "jane.smith@company.com",
            "department": "Marketing",
            "position": "Manager"
        }
        employee2_response = client.post("/employees/", json=employee2_data)
        employee2_id = employee2_response.json()["id"]
        
        # Create tasks for both employees
        task1_data = {
            "title": "Task for Employee 1",
            "employee_id": create_employee.id,
            "priority": "MEDIUM"
        }
        task2_data = {
            "title": "Task for Employee 2",
            "employee_id": employee2_id,
            "priority": "HIGH"
        }
        
        client.post("/tasks/", json=task1_data)
        client.post("/tasks/", json=task2_data)
        
        # Filter by first employee
        response = client.get(f"/tasks/?employee_id={create_employee.id}")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert len(data) == 1
        assert data[0]["employee_id"] == create_employee.id
        assert data[0]["title"] == "Task for Employee 1"

    def test_get_tasks_filtered_by_status(self, client, create_employee):
        """Test getting tasks filtered by status."""
        # Create tasks with different statuses
        task1_data = {
            "title": "Pending Task",
            "employee_id": create_employee.id,
            "priority": "MEDIUM"
        }
        task1_response = client.post("/tasks/", json=task1_data)
        task1_id = task1_response.json()["id"]
        
        task2_data = {
            "title": "Another Task",
            "employee_id": create_employee.id,
            "priority": "HIGH"
        }
        client.post("/tasks/", json=task2_data)
        
        # Update first task to completed
        client.put(f"/tasks/{task1_id}", json={"status": "COMPLETED"})
        
        # Filter by completed status
        response = client.get("/tasks/?status_filter=COMPLETED")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert len(data) == 1
        assert data[0]["status"] == "COMPLETED"
        assert data[0]["title"] == "Pending Task"

    def test_get_task_by_id_success(self, client, create_employee, sample_task_data):
        """Test getting task by ID successfully."""
        task_data = sample_task_data.copy()
        task_data["employee_id"] = create_employee.id
        
        # Create task
        create_response = client.post("/tasks/", json=task_data)
        task_id = create_response.json()["id"]
        
        # Get task by ID
        response = client.get(f"/tasks/{task_id}")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["id"] == task_id
        assert data["title"] == task_data["title"]
        assert data["employee_id"] == create_employee.id

    def test_get_task_by_id_not_found(self, client):
        """Test getting non-existent task returns 404."""
        response = client.get("/tasks/999")
        
        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert "Task not found" in response.json()["detail"]

    def test_update_task_success(self, client, create_employee, sample_task_data):
        """Test successful task update."""
        task_data = sample_task_data.copy()
        task_data["employee_id"] = create_employee.id
        
        # Create task
        create_response = client.post("/tasks/", json=task_data)
        task_id = create_response.json()["id"]
        
        # Update task
        update_data = {
            "title": "Updated Task Title",
            "status": "IN_PROGRESS",
            "priority": "URGENT"
        }
        
        response = client.put(f"/tasks/{task_id}", json=update_data)
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["title"] == update_data["title"]
        assert data["status"] == update_data["status"]
        assert data["priority"] == update_data["priority"]
        # Description should remain unchanged
        assert data["description"] == task_data["description"]

    def test_update_task_to_completed_sets_timestamp(self, client, create_employee, sample_task_data):
        """Test updating task to completed sets completed_at timestamp."""
        task_data = sample_task_data.copy()
        task_data["employee_id"] = create_employee.id
        
        # Create task
        create_response = client.post("/tasks/", json=task_data)
        task_id = create_response.json()["id"]
        
        # Update task to completed
        response = client.put(f"/tasks/{task_id}", json={"status": "COMPLETED"})
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["status"] == "COMPLETED"
        assert data["completed_at"] is not None

    def test_update_task_not_found(self, client):
        """Test updating non-existent task returns 404."""
        update_data = {"title": "Updated Title"}
        response = client.put("/tasks/999", json=update_data)
        
        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert "Task not found" in response.json()["detail"]

    def test_update_task_nonexistent_employee(self, client, create_employee, sample_task_data):
        """Test updating task with non-existent employee fails."""
        task_data = sample_task_data.copy()
        task_data["employee_id"] = create_employee.id
        
        # Create task
        create_response = client.post("/tasks/", json=task_data)
        task_id = create_response.json()["id"]
        
        # Try to update with non-existent employee
        update_data = {"employee_id": 999}
        response = client.put(f"/tasks/{task_id}", json=update_data)
        
        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert "Employee not found" in response.json()["detail"]

    def test_delete_task_success(self, client, create_employee, sample_task_data):
        """Test successful task deletion."""
        task_data = sample_task_data.copy()
        task_data["employee_id"] = create_employee.id
        
        # Create task
        create_response = client.post("/tasks/", json=task_data)
        task_id = create_response.json()["id"]
        
        # Delete task
        response = client.delete(f"/tasks/{task_id}")
        
        assert response.status_code == status.HTTP_204_NO_CONTENT
        
        # Verify task is deleted
        get_response = client.get(f"/tasks/{task_id}")
        assert get_response.status_code == status.HTTP_404_NOT_FOUND

    def test_delete_task_not_found(self, client):
        """Test deleting non-existent task returns 404."""
        response = client.delete("/tasks/999")
        
        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert "Task not found" in response.json()["detail"]

    def test_task_pagination(self, client, create_employee):
        """Test task pagination."""
        # Create multiple tasks
        for i in range(5):
            task_data = {
                "title": f"Task {i}",
                "employee_id": create_employee.id,
                "priority": "MEDIUM"
            }
            client.post("/tasks/", json=task_data)
        
        # Test pagination
        response = client.get("/tasks/?skip=2&limit=2")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert len(data) == 2
