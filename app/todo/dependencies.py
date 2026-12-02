from fastapi import Depends
from sqlmodel import Session

from app.db.session import get_session
from app.todo.repository import TodoRepository
from app.todo.service import TodoService


def get_todo_service(db: Session = Depends(get_session)):  # noqa: B008
    return TodoService(TodoRepository(db))
