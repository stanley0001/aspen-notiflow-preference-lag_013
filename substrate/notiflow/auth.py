from uuid import uuid4

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from notiflow.models import User, store

bearer = HTTPBearer(auto_error=False)


def login(username: str, password: str) -> str | None:
    for user in store.users.values():
        if user.username == username and user.password == password:
            token = uuid4().hex
            store.tokens[token] = user.user_id
            return token
    return None


def get_user_id(token: str) -> str | None:
    return store.tokens.get(token)


def _clear_tokens() -> None:
    store.tokens.clear()


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer),
) -> User:
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required",
        )

    user_id = get_user_id(credentials.credentials)
    user = store.users.get(user_id or "")
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token",
        )
    return user


def require_admin(user: User = Depends(get_current_user)) -> User:
    if user.role != "ADMIN":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required",
        )
    return user
