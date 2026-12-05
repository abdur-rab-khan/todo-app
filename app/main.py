import logging

from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from sqlalchemy.exc import SQLAlchemyError

from app.core.schema import APIResponse
from app.todo.router import todo_router
from app.users.router import user_router

app = FastAPI(title="todo-app")

logger = logging.getLogger(__name__)


"""
+------------------------+
| ❌ Exception Handling  |
+------------------------+
👉 This is how we customly return the error response if it occurs, in our application.
👉 We just provide the "EXCEPTION" in the "exception_handler" and it will directly handles it.
"""


@app.exception_handler(SQLAlchemyError)
async def db_error_handler(request, exc):
    logger.exception("Database error on %s %s", request.method, request.url.path)
    body = APIResponse[None](status=500, message="Server internal error", data=None)
    return JSONResponse(status_code=500, content=body.model_dump())


@app.exception_handler(HTTPException)
def http_exception_handler(_, exc: HTTPException):
    body = APIResponse[None](status=exc.status_code, message=exc.detail, data=None)
    return JSONResponse(status_code=exc.status_code, content=body.model_dump())


app.include_router(user_router, prefix="", tags=["Users"])
app.include_router(todo_router, prefix="/todo", tags=["Todos"])
