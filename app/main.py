import logging

from fastapi import FastAPI
from fastapi.responses import JSONResponse
from sqlalchemy.exc import SQLAlchemyError

from app.todo.router import todo_router
from app.users.router import user_router

app = FastAPI(title="todo-app")

logger = logging.getLogger(__name__)


@app.exception_handler(SQLAlchemyError)
async def db_error_handler(request, exc):
    logger.exception("Database error on %s %s", request.method, request.url.path)
    return JSONResponse({"detail": "Database error"}, status_code=500)


app.include_router(user_router, prefix="", tags=["Users"])
app.include_router(todo_router, prefix="/todo", tags=["Todos"])
