"""
Integration tests for complete workflows in the Employee Productivity Tracker.
"""

import pytest
from fastapi import status


@pytest.mark.integration
class TestEmployeeTaskWorkflow:
    """Test complete workflows involving employees and tasks."""
    
    def test_complete_employee_lifecycle(self, client):
        """Test complete employee lifecycle: create, read, update, delete."""
        # 1. Create employee
        employee_data = {
            "name": "Alice Johnson",
            "email": "alice.johnson@company.com",
            "department": "Product",
            "position": "Product Manager",
            "salary": 95000.0
        }
        
        create_response = client.post("/employees/", json=employee_data)
        assert create_response.status_code == status.HTTP_201_CREATED
        employee_id = create_response.json()["id"]
        
        # 2. Read employee
        get_response = client.get(f"/employees/{employee_id}")
        assert get_response.status_code == status.HTTP_200_OK
        assert get_response.json()["name"] == employee_data["name"]
        
        # 3. Update employee
        update_data = {
            "position": "Senior Product Manager",
            "salary": 105000.0
        }
        update_response = client.put(f"/employees/{employee_id}", json=update_data)
        assert update_response.status_code == status.HTTP_200_OK
        assert update_response.json()["position"] == update_data["position"]
        assert update_response.json()["salary"] == update_data["salary"]
        
        # 4. Delete employee
        delete_response = client.delete(f"/employees/{employee_id}")
        assert delete_response.status_code == status.HTTP_204_NO_CONTENT
        
        # 5. Verify deletion
        get_deleted_response = client.get(f"/employees/{employee_id}")
        assert get_deleted_response.status_code == status.HTTP_404_NOT_FOUND

    def test_complete_task_lifecycle(self, client):
        """Test complete task lifecycle: create employee, create task, update task, delete task."""
        # 1. Create employee first
        employee_data = {
            "name": "Bob Wilson",
            "email": "bob.wilson@company.com",
            "department": "Engineering",
            "position": "Backend Developer"
        }
        employee_response = client.post("/employees/", json=employee_data)
        employee_id = employee_response.json()["id"]
        
        # 2. Create task for employee
        task_data = {
            "title": "Implement payment processing",
            "description": "Add Stripe integration for payment processing",
            "priority": "HIGH",
            "employee_id": employee_id
        }
        
        create_task_response = client.post("/tasks/", json=task_data)
        assert create_task_response.status_code == status.HTTP_201_CREATED
        task_id = create_task_response.json()["id"]
        assert create_task_response.json()["status"] == "PENDING"
        
        # 3. Update task status to in_progress
        update_response = client.put(f"/tasks/{task_id}", json={"status": "IN_PROGRESS"})
        assert update_response.status_code == status.HTTP_200_OK
        assert update_response.json()["status"] == "IN_PROGRESS"
        
        # 4. Complete the task
        complete_response = client.put(f"/tasks/{task_id}", json={"status": "COMPLETED"})
        assert complete_response.status_code == status.HTTP_200_OK
        assert complete_response.json()["status"] == "COMPLETED"
        assert complete_response.json()["completed_at"] is not None
        
        # 5. Delete task
        delete_response = client.delete(f"/tasks/{task_id}")
        assert delete_response.status_code == status.HTTP_204_NO_CONTENT

    def test_employee_with_multiple_tasks(self, client):
        """Test employee with multiple tasks workflow."""
        # Create employee
        employee_data = {
            "name": "Carol Davis",
            "email": "carol.davis@company.com",
            "department": "Design",
            "position": "UX Designer"
        }
        employee_response = client.post("/employees/", json=employee_data)
        employee_id = employee_response.json()["id"]
        
        # Create multiple tasks for the employee
        tasks_data = [
            {
                "title": "Design login page",
                "description": "Create mockups for login page",
                "priority": "HIGH",
                "employee_id": employee_id
            },
            {
                "title": "User research",
                "description": "Conduct user interviews",
                "priority": "MEDIUM",
                "employee_id": employee_id
            },
            {
                "title": "Prototype dashboard",
                "description": "Create interactive prototype",
                "priority": "LOW",
                "employee_id": employee_id
            }
        ]
        
        task_ids = []
        for task_data in tasks_data:
            response = client.post("/tasks/", json=task_data)
            assert response.status_code == status.HTTP_201_CREATED
            task_ids.append(response.json()["id"])
        
        # Get all tasks for this employee
        tasks_response = client.get(f"/tasks/?employee_id={employee_id}")
        assert tasks_response.status_code == status.HTTP_200_OK
        employee_tasks = tasks_response.json()
        assert len(employee_tasks) == 3
        
        # Update different tasks to different statuses
        client.put(f"/tasks/{task_ids[0]}", json={"status": "COMPLETED"})
        client.put(f"/tasks/{task_ids[1]}", json={"status": "IN_PROGRESS"})
        # task_ids[2] remains pending
        
        # Verify task statuses
        completed_tasks = client.get("/tasks/?status_filter=COMPLETED").json()
        in_progress_tasks = client.get("/tasks/?status_filter=IN_PROGRESS").json()
        pending_tasks = client.get("/tasks/?status_filter=PENDING").json()
        
        assert len(completed_tasks) == 1
        assert len(in_progress_tasks) == 1
        assert len(pending_tasks) == 1

    def test_cascade_delete_employee_with_tasks(self, client):
        """Test that deleting employee cascades to delete associated tasks."""
        # Create employee
        employee_data = {
            "name": "David Miller",
            "email": "david.miller@company.com",
            "department": "Marketing",
            "position": "Marketing Specialist"
        }
        employee_response = client.post("/employees/", json=employee_data)
        employee_id = employee_response.json()["id"]
        
        # Create tasks for the employee
        task1_data = {
            "title": "Create marketing campaign",
            "employee_id": employee_id,
            "priority": "HIGH"
        }
        task2_data = {
            "title": "Analyze market trends",
            "employee_id": employee_id,
            "priority": "MEDIUM"
        }
        
        task1_response = client.post("/tasks/", json=task1_data)
        task2_response = client.post("/tasks/", json=task2_data)
        
        task1_id = task1_response.json()["id"]
        task2_id = task2_response.json()["id"]
        
        # Verify tasks exist
        assert client.get(f"/tasks/{task1_id}").status_code == status.HTTP_200_OK
        assert client.get(f"/tasks/{task2_id}").status_code == status.HTTP_200_OK
        
        # Delete employee
        delete_response = client.delete(f"/employees/{employee_id}")
        assert delete_response.status_code == status.HTTP_204_NO_CONTENT
        
        # Verify employee is deleted
        assert client.get(f"/employees/{employee_id}").status_code == status.HTTP_404_NOT_FOUND
        
        # Verify associated tasks are also deleted (cascade delete)
        assert client.get(f"/tasks/{task1_id}").status_code == status.HTTP_404_NOT_FOUND
        assert client.get(f"/tasks/{task2_id}").status_code == status.HTTP_404_NOT_FOUND

    def test_task_reassignment_workflow(self, client):
        """Test reassigning a task from one employee to another."""
        # Create two employees
        employee1_data = {
            "name": "Emma Thompson",
            "email": "emma.thompson@company.com",
            "department": "Engineering",
            "position": "Frontend Developer"
        }
        employee2_data = {
            "name": "Frank Rodriguez",
            "email": "frank.rodriguez@company.com",
            "department": "Engineering",
            "position": "Backend Developer"
        }
        
        employee1_response = client.post("/employees/", json=employee1_data)
        employee2_response = client.post("/employees/", json=employee2_data)
        
        employee1_id = employee1_response.json()["id"]
        employee2_id = employee2_response.json()["id"]
        
        # Create task assigned to first employee
        task_data = {
            "title": "Fix authentication bug",
            "description": "Debug and fix login issues",
            "priority": "URGENT",
            "employee_id": employee1_id
        }
        
        task_response = client.post("/tasks/", json=task_data)
        task_id = task_response.json()["id"]
        
        # Verify task is assigned to first employee
        task_check = client.get(f"/tasks/{task_id}").json()
        assert task_check["employee_id"] == employee1_id
        
        # Reassign task to second employee
        reassign_response = client.put(f"/tasks/{task_id}", json={"employee_id": employee2_id})
        assert reassign_response.status_code == status.HTTP_200_OK
        assert reassign_response.json()["employee_id"] == employee2_id
        
        # Verify task lists
        employee1_tasks = client.get(f"/tasks/?employee_id={employee1_id}").json()
        employee2_tasks = client.get(f"/tasks/?employee_id={employee2_id}").json()
        
        assert len(employee1_tasks) == 0
        assert len(employee2_tasks) == 1
        assert employee2_tasks[0]["title"] == task_data["title"]

    def test_productivity_tracking_scenario(self, client):
        """Test a realistic productivity tracking scenario."""
        # Create a team
        team_members = [
            {
                "name": "Grace Chen",
                "email": "grace.chen@company.com",
                "department": "Engineering",
                "position": "Team Lead"
            },
            {
                "name": "Henry Adams",
                "email": "henry.adams@company.com",
                "department": "Engineering",
                "position": "Developer"
            },
            {
                "name": "Ivy Johnson",
                "email": "ivy.johnson@company.com",
                "department": "Engineering",
                "position": "Developer"
            }
        ]
        
        employee_ids = []
        for member_data in team_members:
            response = client.post("/employees/", json=member_data)
            employee_ids.append(response.json()["id"])
        
        # Assign tasks to team members
        project_tasks = [
            {"title": "Setup CI/CD pipeline", "employee_id": employee_ids[0], "priority": "HIGH"},
            {"title": "Implement user registration", "employee_id": employee_ids[1], "priority": "HIGH"},
            {"title": "Create unit tests", "employee_id": employee_ids[1], "priority": "MEDIUM"},
            {"title": "Design database schema", "employee_id": employee_ids[2], "priority": "HIGH"},
            {"title": "Setup monitoring", "employee_id": employee_ids[0], "priority": "LOW"},
        ]
        
        task_ids = []
        for task_data in project_tasks:
            response = client.post("/tasks/", json=task_data)
            task_ids.append(response.json()["id"])
        
        # Simulate work progress
        # Complete some high priority tasks
        client.put(f"/tasks/{task_ids[0]}", json={"status": "COMPLETED"})  # CI/CD
        client.put(f"/tasks/{task_ids[1]}", json={"status": "COMPLETED"})  # Registration
        client.put(f"/tasks/{task_ids[3]}", json={"status": "IN_PROGRESS"})  # Database
        
        # Check team productivity
        all_tasks = client.get("/tasks/").json()
        completed_tasks = [t for t in all_tasks if t["status"] == "COMPLETED"]
        in_progress_tasks = [t for t in all_tasks if t["status"] == "IN_PROGRESS"]
        pending_tasks = [t for t in all_tasks if t["status"] == "PENDING"]
        
        assert len(completed_tasks) == 2
        assert len(in_progress_tasks) == 1
        assert len(pending_tasks) == 2
        
        # Check individual employee workload
        employee1_tasks = client.get(f"/tasks/?employee_id={employee_ids[0]}").json()
        employee2_tasks = client.get(f"/tasks/?employee_id={employee_ids[1]}").json()
        employee3_tasks = client.get(f"/tasks/?employee_id={employee_ids[2]}").json()
        
        assert len(employee1_tasks) == 2  # Team lead has 2 tasks
        assert len(employee2_tasks) == 2  # Developer 1 has 2 tasks
        assert len(employee3_tasks) == 1  # Developer 2 has 1 task
