from typing import Annotated

import jwt
from fastapi import Depends, Header, HTTPException, Request, status
from starlette.status import HTTP_401_UNAUTHORIZED

from app.core.config import settings
from app.users.dependencies import get_user_service
from app.users.service import UserService


def authentication(
    req: Request,
    service: UserService = Depends(get_user_service),  # noqa: B008
    authorization: Annotated[str | None, Header()] = None,  # noqa: B008
):
    if not authorization:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Unauthrozied request"
        )

    schema, _, token = authorization.partition(" ")
    if schema.lower() != "bearer" or not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Expected 'Authorization: Bearer <token>'",
            headers={"WWW-Authenticate": "Bearer"},
        )

    try:
        # decoding the access token got from the header
        payload = jwt.decode(
            token, key=settings.jwt_secret, algorithms=[settings.jwt_algo]
        )
    except jwt.PyJWTError:
        raise HTTPException(
            status_code=HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        ) from None

    if payload.get("type") != "access":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid access token"
        )

    id = payload.get("sub")
    if id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Unauthrozied request"
        )

    user = service.repo.find_by_id(id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User not found with the email",
        )

    req.state.id = user.id
    req.state.email = user.email
