# import sqlite3
# from fastapi import FastAPI

# app = FastAPI()

# conn = sqlite3.connect('test.db', check_same_thread=False)

# cursor = conn.cursor()
# cursor.execute("""
# CREATE TABLE IF NOT EXISTS todos(
#         id INTEGER PRIMARY KEY,
#         title TEXT,
#         completed TEXT
#     )
# """)

# conn.commit()

# @app.get('/')
# def home():
#     return {
#         'message': 'SQLite connected fine'
#     }

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base, Session
from sqlalchemy import Column, Integer, String
from fastapi import FastAPI, Depends, HTTPException

app = FastAPI()

# Database url
DATABASE_URL = "sqlite:///./test.db"

# Engine Creation for DB Connection
engine = create_engine(
    DATABASE_URL,
    connect_args={
        "check_same_thread": False
    }
)

# Session for DB Operations 
sessionLocal = sessionmaker(bind=engine)

# Base for model
Base = declarative_base()

class Todo(Base):
    __tablename__ = 'todos'

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String)
    completed = Column(String)

Base.metadata.create_all(bind=engine)

def get_db():
    db = sessionLocal()
    try:
        yield db
    finally:
        db.close()

# @app.get('/')
# def home(db: Session=Depends(get_db)):
#     return {
#         'message': 'DB connected fine'
#     }

# Create or POST API 
@app.post('/todos')
def create_todo(title: str, db: Session = Depends(get_db)):
    new_todo = Todo(title=title, completed="False")
    db.add(new_todo)
    db.commit()
    db.refresh(new_todo)
    return {
        'message': 'Todo created successfully',
        'todo_data': new_todo
    }

# Get API to real all data
@app.get('/todos')
def get_todos(db: Session = Depends(get_db)):
    todos = db.query(Todo).all()
    return {
        'message': 'Todos retrieved successfully',
        'todo_data': todos
    }

# Get API to read a single data
@app.get('/todos/{todo_id}')
def get_todo(todo_id: int, db: Session = Depends(get_db)):
    todo = db.query(Todo).filter(Todo.id == todo_id).first()
    if not todo:
        raise HTTPException(status_code=404, detail="Todo not found")
    return {
        'message': 'Todo retrieved successfully',
        'todo_data': todo
    }

# Update or Put API to update a single data
@app.put('/todos/{todo_id}')
def update_todo(todo_id: int, title: str, completed: str, db: Session = Depends(get_db)):
    todo = db.query(Todo).filter(Todo.id == todo_id).first()
    if not todo:
        raise HTTPException(status_code=404, detail="Todo not found")
    todo.title = title
    todo.completed = completed
    db.commit()
    db.refresh(todo)
    return {
        'message': 'Todo updated successfully',
        'todo_data': todo
    }

# Delete API to delete a single data
@app.delete('/todos/{todo_id}')
def delete_todo(todo_id: int, db: Session = Depends(get_db)):
    todo = db.query(Todo).filter(Todo.id == todo_id).first()
    if not todo:
        raise HTTPException(status_code=404, detail="Todo not found")
    db.delete(todo)
    db.commit()
    return {
        'message': 'Todo deleted successfully'
    }
