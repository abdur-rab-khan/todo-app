from fastapi import HTTPException
from sqlalchemy.exc import NoResultFound
from sqlmodel import Session, select

from app.todo.models import Todo
from app.todo.schemas import CreateTodo, UpdateTodo


class TodoRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_user_todo(self, user_id: str):
        return self.db.exec(select(Todo).where(Todo.user_id == user_id)).all()

    def insert_todo(self, user_id: str, todo: CreateTodo):
        new_todo = Todo(title=todo.title, description=todo.description, user_id=user_id)

        self.db.add(new_todo)
        self.db.commit()
        self.db.refresh(new_todo)

        return new_todo

    def delete_todo(self, user_id: str, todo_id: str):
        try:
            # By adding more "conditions" after "," is assume as AND between each operator
            todo = self.db.exec(
                select(Todo).where(Todo.user_id == user_id, Todo.id == todo_id)
            ).one()
        except NoResultFound:
            raise HTTPException(status_code=404, detail="No todo found with the id")

        self.db.delete(todo)
        self.db.commit()

    def update_todo(self, user_id: str, todo_id: str, todo: UpdateTodo):
        try:
            # By adding more "conditions" after "," is assume as AND between each operator
            t = self.db.exec(
                select(Todo).where(Todo.user_id == user_id, Todo.id == todo_id)
            ).one()
        except NoResultFound:
            raise HTTPException(status_code=404, detail="No todo found with the id")

        if todo.title is not None:
            t.title = todo.title

        if todo.description is not None:
            t.description = todo.description

        if todo.is_done is not None:
            t.is_done = todo.is_done

        self.db.add(t)
        self.db.commit()
        self.db.refresh(t)

        return t
