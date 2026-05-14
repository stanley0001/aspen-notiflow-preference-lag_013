from dataclasses import asdict, dataclass
from typing import Dict, List

NOTIFICATION_TYPES = {
    "marketing",
    "product_updates",
    "security",
    "billing",
    "system",
}


@dataclass
class User:
    user_id: str
    username: str
    password: str
    role: str
    subscribed_types: List[str]


@dataclass
class QueuedNotification:
    id: str
    notif_type: str
    subject: str
    body: str
    queued_at: float
    recipients_snapshot: List[str]
    processed: bool = False


@dataclass
class InboxItem:
    notification_id: str
    notif_type: str
    subject: str
    body: str
    delivered_at: float


class InMemoryStore:
    def __init__(self) -> None:
        self.users: Dict[str, User] = {}
        self.tokens: Dict[str, str] = {}
        self.queue: List[QueuedNotification] = []
        self.inboxes: Dict[str, List[InboxItem]] = {}

    def reset(self) -> None:
        self.users.clear()
        self.tokens.clear()
        self.queue.clear()
        self.inboxes.clear()


store = InMemoryStore()


def seed(target: InMemoryStore) -> None:
    target.users = {
        "u-alice": User(
            "u-alice",
            "alice",
            "alice123",
            "USER",
            ["marketing", "product_updates", "security"],
        ),
        "u-bob": User(
            "u-bob",
            "bob",
            "bob123",
            "USER",
            ["security", "billing"],
        ),
        "u-charlie": User(
            "u-charlie",
            "charlie",
            "charlie123",
            "USER",
            ["marketing", "billing", "product_updates"],
        ),
        "u-admin": User(
            "u-admin",
            "admin",
            "admin123",
            "ADMIN",
            sorted(NOTIFICATION_TYPES),
        ),
    }
    target.inboxes = {user_id: [] for user_id in target.users}


def user_to_dict(user: User) -> Dict[str, object]:
    return asdict(user)


def queue_item_to_dict(item: QueuedNotification) -> Dict[str, object]:
    return asdict(item)


def inbox_item_to_dict(item: InboxItem) -> Dict[str, object]:
    return asdict(item)


seed(store)
