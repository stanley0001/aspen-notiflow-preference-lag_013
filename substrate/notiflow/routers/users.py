from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel

from notiflow.auth import get_current_user
from notiflow.models import NOTIFICATION_TYPES, User, store

router = APIRouter()


class PreferencesPatchRequest(BaseModel):
    subscribed_types: list[str]


def _get_target_user(user_id: str) -> User:
    user = store.users.get(user_id)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )
    return user


def _require_owner_or_admin(actor: User, user_id: str) -> None:
    if actor.role != "ADMIN" and actor.user_id != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Forbidden",
        )


@router.get("/users/{user_id}/preferences")
def get_preferences(
    user_id: str,
    actor: User = Depends(get_current_user),
) -> dict[str, object]:
    _get_target_user(user_id)
    _require_owner_or_admin(actor, user_id)
    return {
        "user_id": user_id,
        "subscribed_types": list(store.users[user_id].subscribed_types),
    }


@router.patch("/users/{user_id}/preferences")
def patch_preferences(
    user_id: str,
    payload: PreferencesPatchRequest,
    actor: User = Depends(get_current_user),
) -> dict[str, object]:
    user = _get_target_user(user_id)
    _require_owner_or_admin(actor, user_id)

    invalid = sorted({item for item in payload.subscribed_types if item not in NOTIFICATION_TYPES})
    if invalid:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Invalid notification types: {', '.join(invalid)}",
        )

    deduped = list(dict.fromkeys(payload.subscribed_types))
    user.subscribed_types = deduped
    return {"user_id": user.user_id, "subscribed_types": list(user.subscribed_types)}
