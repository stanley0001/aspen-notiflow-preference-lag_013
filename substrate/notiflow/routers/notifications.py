import time
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel

from notiflow.auth import get_current_user, require_admin
from notiflow.models import (
    InboxItem,
    NOTIFICATION_TYPES,
    QueuedNotification,
    User,
    inbox_item_to_dict,
    queue_item_to_dict,
    store,
)

router = APIRouter()


class EnqueueRequest(BaseModel):
    notif_type: str
    subject: str
    body: str


def _require_owner_or_admin(actor: User, user_id: str) -> None:
    if user_id not in store.users:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )
    if actor.role != "ADMIN" and actor.user_id != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Forbidden",
        )


@router.post("/notifications/enqueue")
def enqueue_notification(
    payload: EnqueueRequest,
    _: User = Depends(require_admin),
) -> dict[str, object]:
    if payload.notif_type not in NOTIFICATION_TYPES:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Unknown notification type",
        )

    recipients_snapshot = [
        user_id
        for user_id, user in store.users.items()
        if payload.notif_type in user.subscribed_types
    ]

    queued = QueuedNotification(
        id=f"n-{uuid4().hex[:10]}",
        notif_type=payload.notif_type,
        subject=payload.subject,
        body=payload.body,
        queued_at=time.time(),
        recipients_snapshot=recipients_snapshot,
    )
    store.queue.append(queued)
    return {"notification_id": queued.id, "recipient_count": len(recipients_snapshot)}


@router.post("/notifications/process")
def process_notifications(
    _: User = Depends(require_admin),
) -> dict[str, int]:
    processed = 0
    delivered = 0

    for item in store.queue:
        if item.processed:
            continue

        for user_id in item.recipients_snapshot:
            store.inboxes.setdefault(user_id, []).append(
                InboxItem(
                    notification_id=item.id,
                    notif_type=item.notif_type,
                    subject=item.subject,
                    body=item.body,
                    delivered_at=time.time(),
                )
            )
            delivered += 1

        item.processed = True
        processed += 1

    return {"processed": processed, "delivered": delivered}


@router.get("/notifications/queue")
def get_queue(
    _: User = Depends(require_admin),
) -> dict[str, object]:
    return {"items": [queue_item_to_dict(item) for item in store.queue]}


@router.get("/users/{user_id}/inbox")
def get_inbox(
    user_id: str,
    actor: User = Depends(get_current_user),
) -> dict[str, object]:
    _require_owner_or_admin(actor, user_id)
    items = store.inboxes.get(user_id, [])
    return {"user_id": user_id, "items": [inbox_item_to_dict(item) for item in items]}
