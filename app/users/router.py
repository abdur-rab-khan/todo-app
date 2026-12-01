from typing import Annotated

from fastapi import APIRouter, Cookie, Depends, Request, Response

from app.core.authentication import authentication
from app.users.dependencies import get_user_service
from app.users.schemas import CreateUser, LoginUser, UpdateUser, UserData
from app.users.service import UserService

user_router = APIRouter()


@user_router.post("/sign-up", response_model=UserData)
def create_user(
    res: Response,
    data: CreateUser,
    service: UserService = Depends(get_user_service),  # noqa: B008
):
    return service.create_user(data, res)


@user_router.post("/sign-in", response_model=UserData)
def login_user(
    res: Response,
    data: LoginUser,
    service: UserService = Depends(get_user_service),  # noqa: B008
):
    return service.login_user(res, data)


@user_router.post("/sign-out", dependencies=[Depends(authentication)])
def sign_out(
    req: Request,
    res: Response,
    service: UserService = Depends(get_user_service),  # noqa: B008
):
    return service.logout_user(req.state.id, res)


@user_router.patch(
    "/update-user", response_model=UserData, dependencies=[Depends(authentication)]
)
def update_user(
    data: UpdateUser,
    req: Request,
    service: UserService = Depends(get_user_service),  # noqa: B008
):
    return service.update_user(req.state.id, data)


@user_router.get(
    "/user", response_model=UserData, dependencies=[Depends(authentication)]
)
def get_user(req: Request, service: UserService = Depends(get_user_service)):  # noqa: B008
    return service.get_user(req.state.email)


@user_router.post("/auth/refresh")
def refresh_token(
    res: Response,
    service: UserService = Depends(get_user_service),  # noqa: B008
    refresh_token: Annotated[str | None, Cookie(alias="refresh_token")] = None,
):
    return service.refresh(refresh_token, res)
