from src.tasks.dtos import TaskSchema
from sqlalchemy.orm import Session
from src.tasks.models import TaskModel
from fastapi import HTTPException

def create_task(body: TaskSchema, db: Session):
    data = body.model_dump()

    new_task = TaskModel(title=data["title"],description=data["description"],is_completed=data["is_completed"])

    db.add(new_task)
    db.commit()
    db.refresh(new_task)

    return {
        "status": "Task created successfully",
        "data": new_task
    }

def get_tasks(db:Session):
    tasks=db.query(TaskModel).all()
    return {
            "status": "All Tasks ", "data": tasks
        }

def get_one_task(task_id:int, db:Session):
    one_task=db.query(TaskModel).get(task_id)
    if not one_task:
        return HTTPException(404,detail="Task ID is incorrect.")
    
    return {
            "status": "Task ", "data": one_task
        }

def update_task(task_id: int, body: TaskSchema, db: Session):
    task = db.query(TaskModel).filter(TaskModel.id == task_id).first()

    if not task:
        return {"status": "Task not found"}

    data = body.model_dump()

    for key, value in data.items():
        setattr(task, key, value)

    db.commit()
    db.refresh(task)

    return {
        "status": "Task updated successfully", "data": task
    }

def delete_task(task_id: int, db: Session):
    task = db.query(TaskModel).filter(TaskModel.id == task_id).first()

    if not task:
        return {"status": "Task not found"}

    db.delete(task)
    db.commit()

    return {
        "status": "Task deleted successfully"
    }