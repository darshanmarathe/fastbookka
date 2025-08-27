from fastapi import APIRouter, HTTPException, status, Depends
from typing import List, Dict

from models.user import User, UserLogin, UserPasswordChange
from repositories.userrepo import UserRepository
from datetime import datetime, timedelta, timezone
from passlib.context import CryptContext  # type: ignore
import importlib.metadata as importlib_metadata
from utils.auth import jwt_auth
import jwt
from utils.env import ENV
import importlib.metadata as importlib_metadata


class UserController:
    def __init__(self):
        self.router = APIRouter(prefix="/users", tags=["users"])
        self.setup_routes()
        self.userRepo = UserRepository()
        self.pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

    def setup_routes(self):
        self.router.get("/")(self.index)
        self.router.get("/{id}")(self.show)
        self.router.post("/")(self.store)
        self.router.post("/login")(self.login)
        self.router.put("/{id}/password")(self.change_password)
        # self.router.put("/{id}")(self.update)
        # self.router.delete("/{id}")(self.destroy)

    def index(self, user: dict = Depends(jwt_auth)) -> List[User]:
        return self.userRepo.get_all_users()

    def show(self, id: int, user: dict = Depends(jwt_auth)) -> User:
        user = self.userRepo.get_user(id)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="User not found"
            )
        return user

    def store(self, user: User) -> User:
        # Strong password check
        if (
            len(user.password) < 8
            or not any(c.isdigit() for c in user.password)
            or not any(c.isupper() for c in user.password)
            or not any(c.islower() for c in user.password)
        ):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Password must be at least 8 characters long and contain upper, lower case letters and digits.",
            )
        # Duplicate username check
        if self.userRepo.check_user_or_email_exists(user.username, user.email):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Username or email already exists.",
            )
        user.password = self.pwd_context.hash(user.password)
        user.createdAt = datetime.now()
        new_user = self.userRepo.add_user(user)
        return new_user

    def login(self, user: UserLogin) -> Dict[str, str]:
        db_user = self.userRepo.get_user_by_username(user.username)
        if not db_user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials"
            )

        try:
            valid = self.pwd_context.verify(user.password, db_user.password)
        except AttributeError:
            # Likely bcrypt/passlib incompatibility — surface versions for debugging
            try:
                bcrypt_ver = importlib_metadata.version("bcrypt")
            except Exception:
                bcrypt_ver = "unknown"
            try:
                passlib_ver = importlib_metadata.version("passlib")
            except Exception:
                passlib_ver = "unknown"
            detail = (
                "Password verification failed due to bcrypt/passlib incompatibility. "
                f"bcrypt={bcrypt_ver} passlib={passlib_ver}. "
                "Run `poetry add --upgrade bcrypt passlib` or reinstall bcrypt."
            )
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=detail
            )

        if not valid:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials"
            )

        # Create JWT
        secret = ENV.get("JWT_SECRET", "change-me")
        try:
            exp_seconds = int(ENV.get("JWT_EXP_SECONDS", 3600))
        except Exception:
            exp_seconds = 3600

        now = datetime.now(timezone.utc)
        payload = {
            "sub": db_user.username,
            "user_id": db_user.id,
            "iat": int(now.timestamp()),
            "exp": int((now + timedelta(seconds=exp_seconds)).timestamp()),
        }
        token = jwt.encode(payload, secret, algorithm="HS256")
        return {"access_token": token, "token_type": "bearer"}

    def change_password(
        self,
        id: int,
        password_change: UserPasswordChange,
        user: dict = Depends(jwt_auth),
    ) -> bool:
        db_user = self.userRepo.get_user(id)
        if not db_user or not self.pwd_context.verify(
            password_change.old_password, db_user.password
        ):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials"
            )
        db_user.password = self.pwd_context.hash(password_change.new_password)
        return self.userRepo.update_user(id, db_user)

    # def update(self, id: int, user: User) -> User:
    #     existing = self.userRepo.get_user(id)
    #     if not existing:
    #         raise HTTPException(
    #             status_code=status.HTTP_404_NOT_FOUND, detail="User not found"
    #         )
    #     # Don't update password here
    #     user.password = existing.password
    #     updated = self.userRepo.update_user(id, user)
    #     if not updated:
    #         raise HTTPException(
    #             status_code=status.HTTP_400_BAD_REQUEST, detail="Update failed"
    #         )
    #     return self.userRepo.get_user(id)

    # def destroy(self, id: int) -> User:
    #     user = self.userRepo.get_user(id)
    #     if not user:
    #         raise HTTPException(
    #             status_code=status.HTTP_404_NOT_FOUND, detail="User not found"
    #         )
    #     self.userRepo.delete_user(id)
    #     return user
