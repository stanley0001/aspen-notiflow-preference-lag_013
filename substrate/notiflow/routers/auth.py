from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel

from notiflow.auth import login
from notiflow.models import store

router = APIRouter()


class LoginRequest(BaseModel):
    username: str
    password: str


@router.post("/auth/login")
def login_route(payload: LoginRequest) -> dict[str, str]:
    token = login(payload.username, payload.password)
    if token is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials",
        )

    user = store.users[store.tokens[token]]
    return {"token": token, "role": user.role, "user_id": user.user_id}
