#!/usr/bin/env python3
"""
Demo script to showcase the new Employee Productivity Tracker features:
1. Manager-Employee hierarchy
2. Project assignments
3. Hours tracking for tasks
"""

import requests
import json

BASE_URL = "http://localhost:8000"

def demo_new_features():
    print("🚀 Employee Productivity Tracker - New Features Demo")
    print("=" * 60)
    
    # 1. Create a manager
    print("\n1. Creating a Manager...")
    manager_data = {
        "name": "Alice Johnson",
        "email": "alice.johnson@company.com",
        "department": "Engineering",
        "position": "Engineering Manager",
        "project": "Platform Development"
    }
    
    manager_response = requests.post(f"{BASE_URL}/employees/", json=manager_data)
    manager = manager_response.json()
    manager_id = manager["id"]
    print(f"✅ Manager created: {manager['name']} (ID: {manager_id})")
    
    # 2. Create employees reporting to the manager
    print("\n2. Creating Employees with Manager Assignment...")
    employees_data = [
        {
            "name": "Bob Smith",
            "email": "bob.smith@company.com",
            "department": "Engineering",
            "position": "Senior Developer",
            "project": "Authentication System",
            "manager_id": manager_id
        },
        {
            "name": "Carol Davis",
            "email": "carol.davis@company.com",
            "department": "Engineering",
            "position": "Frontend Developer",
            "project": "User Interface",
            "manager_id": manager_id
        }
    ]
    
    employee_ids = []
    for emp_data in employees_data:
        response = requests.post(f"{BASE_URL}/employees/", json=emp_data)
        employee = response.json()
        employee_ids.append(employee["id"])
        print(f"✅ Employee created: {employee['name']} (ID: {employee['id']}) -> Reports to Manager ID: {manager_id}")
    
    # 3. Get manager's subordinates
    print(f"\n3. Getting Manager's Subordinates...")
    subordinates_response = requests.get(f"{BASE_URL}/employees/{manager_id}/subordinates")
    subordinates = subordinates_response.json()
    print(f"✅ Manager {manager['name']} has {len(subordinates)} subordinates:")
    for sub in subordinates:
        print(f"   - {sub['name']} ({sub['position']}) - Project: {sub['project']}")
    
    # 4. Get employees by project
    print(f"\n4. Getting Employees by Project...")
    project_response = requests.get(f"{BASE_URL}/employees/by-project/Authentication System")
    project_employees = project_response.json()
    print(f"✅ Project 'Authentication System' has {len(project_employees)} employees:")
    for emp in project_employees:
        print(f"   - {emp['name']} ({emp['position']})")
    
    # 5. Create tasks with hours estimation
    print(f"\n5. Creating Tasks with Hours Tracking...")
    tasks_data = [
        {
            "title": "Implement JWT Authentication",
            "description": "Add JWT-based authentication to the API",
            "priority": "HIGH",
            "employee_id": employee_ids[0],
            "estimated_hours": 16.0,
            "hours_worked": 0.0
        },
        {
            "title": "Design Login UI",
            "description": "Create responsive login interface",
            "priority": "MEDIUM",
            "employee_id": employee_ids[1],
            "estimated_hours": 12.0,
            "hours_worked": 0.0
        }
    ]
    
    task_ids = []
    for task_data in tasks_data:
        response = requests.post(f"{BASE_URL}/tasks/", json=task_data)
        task = response.json()
        task_ids.append(task["id"])
        print(f"✅ Task created: '{task['title']}' -> Assigned to Employee ID: {task['employee_id']}")
        print(f"   Estimated: {task['estimated_hours']}h, Worked: {task['hours_worked']}h")
    
    # 6. Add hours worked to tasks
    print(f"\n6. Adding Hours Worked to Tasks...")
    
    # Add hours to first task
    hours_data = {"hours_to_add": 4.5}
    response = requests.put(f"{BASE_URL}/tasks/{task_ids[0]}/hours", json=hours_data)
    updated_task = response.json()
    print(f"✅ Added 4.5 hours to '{updated_task['title']}'")
    print(f"   Total hours worked: {updated_task['hours_worked']}h")
    
    # Add more hours
    hours_data = {"hours_to_add": 3.0}
    requests.put(f"{BASE_URL}/tasks/{task_ids[0]}/hours", json=hours_data)
    
    # Add hours to second task
    hours_data = {"hours_to_add": 6.0}
    requests.put(f"{BASE_URL}/tasks/{task_ids[1]}/hours", json=hours_data)
    
    # 7. Get employee hours summary
    print(f"\n7. Getting Employee Hours Summary...")
    for i, emp_id in enumerate(employee_ids):
        response = requests.get(f"{BASE_URL}/tasks/employee/{emp_id}/hours-summary")
        summary = response.json()
        print(f"✅ Hours Summary for {summary['employee_name']}:")
        print(f"   Total Hours Worked: {summary['total_hours_worked']}h")
        print(f"   Total Estimated: {summary['total_estimated_hours']}h")
        print(f"   Completed Hours: {summary['completed_hours']}h")
        print(f"   Tasks: {summary['completed_tasks']}/{summary['total_tasks']} completed")
    
    # 8. Update task status and add more hours
    print(f"\n8. Completing a Task...")
    
    # Complete first task and add final hours
    update_data = {"status": "COMPLETED"}
    requests.put(f"{BASE_URL}/tasks/{task_ids[0]}", json=update_data)
    
    # Add final hours
    hours_data = {"hours_to_add": 1.5}
    response = requests.put(f"{BASE_URL}/tasks/{task_ids[0]}/hours", json=hours_data)
    completed_task = response.json()
    
    print(f"✅ Task '{completed_task['title']}' completed!")
    print(f"   Final hours worked: {completed_task['hours_worked']}h")
    print(f"   Estimated: {completed_task['estimated_hours']}h")
    
    # 9. Final hours summary
    print(f"\n9. Final Hours Summary...")
    response = requests.get(f"{BASE_URL}/tasks/employee/{employee_ids[0]}/hours-summary")
    final_summary = response.json()
    print(f"✅ Final Summary for {final_summary['employee_name']}:")
    print(f"   Total Hours Worked: {final_summary['total_hours_worked']}h")
    print(f"   Completed Hours: {final_summary['completed_hours']}h")
    print(f"   Tasks Completed: {final_summary['completed_tasks']}/{final_summary['total_tasks']}")
    
    print("\n" + "=" * 60)
    print("🎉 Demo completed! New features working perfectly:")
    print("   ✅ Manager-Employee hierarchy")
    print("   ✅ Project assignments")  
    print("   ✅ Hours tracking and estimation")
    print("   ✅ Productivity summaries")

if __name__ == "__main__":
    try:
        demo_new_features()
    except requests.exceptions.ConnectionError:
        print("❌ Error: Could not connect to the API server.")
        print("   Make sure the server is running: uvicorn app.main:app --reload")
    except Exception as e:
        print(f"❌ Error: {e}")
