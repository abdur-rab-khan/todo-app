from app.todo.repository import TodoRepository
from app.todo.schemas import CreateTodo, UpdateTodo


class TodoService:
    def __init__(self, repo: TodoRepository) -> None:
        self.repo = repo

    def get_todos(self, user_id: str):
        return self.repo.get_user_todo(user_id)

    def create_todo(self, user_id: str, todo: CreateTodo):
        return self.repo.insert_todo(user_id, todo)

    def delete_todo(self, user_id: str, todo_id: str):
        return self.repo.delete_todo(user_id, todo_id)

    def update_todo(self, user_id: str, todo_id: str, todo: UpdateTodo):
        return self.repo.update_todo(user_id, todo_id, todo)
