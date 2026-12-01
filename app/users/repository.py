from uuid import UUID

from fastapi import HTTPException
from pwdlib import PasswordHash
from sqlmodel import Session, select
from starlette import status

from app.users.models import User
from app.users.schemas import CreateUser, UpdateUser


class UserRepository:
    def __init__(self, db: Session):
        self.db = db

    def find_by_email(self, email: str):
        return self.db.exec(select(User).where(User.email == email)).first()

    def find_by_id(self, id: str):
        return self.db.exec(select(User).where(User.id == id)).first()

    def create_user(self, data: CreateUser):
        password_hash = PasswordHash.recommended()
        hashed_password = password_hash.hash(data.password)

        user = User(
            email=data.email,
            dob=data.dob,
            first_name=data.first_name,
            last_name=data.last_name,
            password=hashed_password,
            profile_url=data.profile_url,
        )

        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)

        return user

    def clear_refresh_token(self, user_id: str):
        user = self.db.exec(select(User).where(User.id == user_id)).one()
        user.refresh_token = None
        self.db.add(user)
        self.db.commit()

    def refresh_token(self, user_id: str, refresh_token: str):
        user = self.find_by_id(user_id)
        if user is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, detail="User does not exists"
            )
        user.refresh_token = refresh_token
        self.db.add(user)
        self.db.commit()

    def update_user(self, id: str, data: UpdateUser):
        user = self.find_by_id(id)

        if not user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid user id"
            )

        # If user tried to provide any infromation in the data i'll update it except password and refresh token
        if data.email:
            user.email = data.email

        if data.dob:
            user.dob = data.dob

        if data.first_name:
            user.first_name = data.first_name

        if data.last_name:
            user.last_name = data.last_name

        if data.profile_url:
            user.profile_url = data.profile_url

        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)

        return user
