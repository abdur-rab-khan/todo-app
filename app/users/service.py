from datetime import datetime, timedelta
from typing import Literal
from uuid import UUID

import jwt
from fastapi import HTTPException, Response, status
from fastapi.responses import JSONResponse
from pwdlib import PasswordHash

from app.core.config import settings
from app.users.repository import UserRepository
from app.users.schemas import CreateUser, LoginUser, UpdateUser

JWT_ALGO = settings.jwt_algo
JWT_SECRET = settings.jwt_secret

ACCESS_COOKIE_NAME = "access_token"
REFRESH_COOKIE_NAME = "refresh_token"

ACCESS_TOKEN_EXPIRE = settings.access_token_expire
REFRESH_TOKEN_EXPIRE = settings.refresh_token_expire

ACCESS_TOKEN_PATH = settings.access_token_path
REFRESH_TOKEN_PATH = settings.refresh_token_path


class UserService:
    def __init__(self, repo: UserRepository):
        self.repo = repo

    def get_user(self, email: str):
        return self.repo.find_by_email(email)

    def create_user(self, data: CreateUser, res: Response):
        if self.repo.find_by_email(data.email):
            raise HTTPException(status_code=400, detail="Email already exist")

        user = self.repo.create_user(data)

        access_token = self.__create_jwt_token(
            user.id,
            user.email,
            "access",
            ACCESS_TOKEN_EXPIRE,
        )
        refresh_token = self.__create_jwt_token(
            user.id, user.email, "refresh", REFRESH_TOKEN_EXPIRE
        )

        # adding the refresh token for the first time
        self.repo.refresh_token(str(user.id), refresh_token)

        res.set_cookie(
            key=ACCESS_COOKIE_NAME,
            value=access_token,
            path=ACCESS_TOKEN_PATH,
            secure=True,
            httponly=True,
            samesite="lax",
            max_age=ACCESS_TOKEN_EXPIRE,
        )
        res.set_cookie(
            key=REFRESH_COOKIE_NAME,
            value=refresh_token,
            path=REFRESH_TOKEN_PATH,
            secure=True,
            httponly=True,
            samesite="lax",
            max_age=REFRESH_TOKEN_EXPIRE,
        )

        return user

    def login_user(self, res: Response, data: LoginUser):
        user = self.repo.find_by_email(data.email)
        if not user or not PasswordHash.recommended().verify(
            hash=user.password, password=data.password
        ):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid email or password",
            )

        access_token = self.__create_jwt_token(
            user.id,
            user.email,
            "access",
            ACCESS_TOKEN_EXPIRE,
        )
        refresh_token = self.__create_jwt_token(
            user.id,
            user.email,
            "refresh",
            REFRESH_TOKEN_EXPIRE,
        )

        # set the refresh token in the database
        self.repo.refresh_token(str(user.id), refresh_token)

        res.set_cookie(
            key=ACCESS_COOKIE_NAME,
            value=access_token,
            path=ACCESS_TOKEN_PATH,
            secure=True,
            httponly=True,
            samesite="lax",
            max_age=ACCESS_TOKEN_EXPIRE,
        )
        res.set_cookie(
            key=REFRESH_COOKIE_NAME,
            value=refresh_token,
            path=REFRESH_TOKEN_PATH,
            secure=True,
            httponly=True,
            samesite="lax",
            max_age=REFRESH_TOKEN_EXPIRE,
        )

        return user

    def logout_user(self, user_id: str, res: Response):
        self.repo.clear_refresh_token(user_id)
        res.delete_cookie(
            key=ACCESS_COOKIE_NAME,
            path=ACCESS_TOKEN_PATH,
            secure=True,
            httponly=True,
            samesite="lax",
        )
        res.delete_cookie(
            key=REFRESH_COOKIE_NAME,
            path=REFRESH_TOKEN_PATH,
            secure=True,
            httponly=True,
            samesite="lax",
        )

    def update_user(self, id: str, data: UpdateUser):
        return self.repo.update_user(id, data)

    def refresh(self, refresh_token: str | None, res: Response):
        # If refresh_token isn't there in the header mean it's time to sign-in again
        if not refresh_token:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid refresh token"
            )

        try:
            payload = jwt.decode(refresh_token, key=JWT_SECRET, algorithms=[JWT_ALGO])
        except jwt.PyJWTError:
            raise HTTPException(
                401,
                "Invalid or expired refresh token",
                headers={"WWW-Authenticate": "Bearer"},
            ) from None

        if payload.get("type") != "refresh":
            raise HTTPException(401, "Session revoked")

        user = self.repo.find_by_id(payload["sub"])
        if user is None or user.refresh_token != refresh_token:
            raise HTTPException(401, "Session revoked")

        new_access = self.__create_jwt_token(
            user.id, user.email, "access", ACCESS_TOKEN_EXPIRE
        )
        new_refresh = self.__create_jwt_token(
            user.id, user.email, "refresh", REFRESH_TOKEN_EXPIRE
        )

        # updating the refresh token in the db as well
        self.repo.refresh_token(str(user.id), new_refresh)

        res.set_cookie(
            ACCESS_COOKIE_NAME,
            value=new_access,
            path="/",
            httponly=True,
            samesite="lax",
            max_age=ACCESS_TOKEN_EXPIRE,
        )
        res.set_cookie(
            REFRESH_COOKIE_NAME,
            value=new_refresh,
            path="/auth/refresh",
            httponly=True,
            samesite="lax",
            max_age=REFRESH_TOKEN_EXPIRE,
        )

        return JSONResponse(
            status_code=200, content={"status": True, "message": "Token is refreshed"}
        )

    # Private method for creating refresh token
    def __create_jwt_token(
        self,
        id: UUID | None,
        email: str,
        type: Literal["access", "refresh"],
        expire_in: int,
    ):
        now = datetime.now()
        token = jwt.encode(
            {
                "sub": str(id),
                "email": email,
                "type": type,
                "exp": now + timedelta(seconds=expire_in),
            },
            JWT_SECRET,
            JWT_ALGO,
        )
        return token
