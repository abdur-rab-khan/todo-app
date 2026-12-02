from fastapi import APIRouter, Depends, Request
from sqlmodel import Sequence

from app.core.authentication import authentication
from app.core.schema import APIResponse
from app.todo.dependencies import get_todo_service
from app.todo.models import Todo
from app.todo.schemas import CreateTodo, UpdateTodo
from app.todo.service import TodoService

todo_router = APIRouter()


@todo_router.get(
    "/",
    dependencies=[Depends(authentication)],
    response_model=APIResponse[list[Todo]],
)
def all_todos(req: Request, service: TodoService = Depends(get_todo_service)):  # noqa: B008
    return APIResponse(
        status=200,
        message="Todo's are fetched successfully",
        data=service.get_todos(req.state.id),
    )


@todo_router.post(
    "/",
    status_code=201,
    dependencies=[Depends(authentication)],
    response_model=APIResponse[Todo],
)
def create_todo(
    req: Request,
    data: CreateTodo,
    service: TodoService = Depends(get_todo_service),  # noqa: B008
):
    return APIResponse(
        status=201,
        message="Todo is added successfully",
        data=service.create_todo(req.state.id, data),
    )


@todo_router.delete(
    "/{todo_id}",
    dependencies=[Depends(authentication)],
    response_model=APIResponse[None],
)
def delete_todo(
    req: Request,
    todo_id: str,
    service: TodoService = Depends(get_todo_service),  # noqa: B008
):
    return APIResponse(
        status=200,
        message="Todo is deleted successfully",
        data=service.delete_todo(req.state.id, todo_id),
    )


@todo_router.put(
    "/{todo_id}",
    response_model=APIResponse[Todo],
    dependencies=[Depends(authentication)],
)
def update_todo(
    req: Request,
    todo_id: str,
    todo: UpdateTodo,
    service: TodoService = Depends(get_todo_service),  # noqa: B008
):
    return APIResponse(
        status=200,
        message="Todo is updated successfully",
        data=service.update_todo(req.state.id, todo_id, todo),
    )
