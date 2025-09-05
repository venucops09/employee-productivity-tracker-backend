from fastapi import FastAPI
from . import models, database
from .routers import employee, task

# Create DB tables
models.Base.metadata.create_all(bind=database.engine)

app = FastAPI(
    title="Employee Productivity Tracker",
    description="A comprehensive API for tracking employee productivity and task management",
    version="1.0.0"
)

# Include routers
app.include_router(employee.router)
app.include_router(task.router)

@app.get("/")
async def root():
    return {"message": "Welcome to Employee Productivity Tracker API"}
