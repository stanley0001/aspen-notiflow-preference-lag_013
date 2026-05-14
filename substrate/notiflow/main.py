from fastapi import FastAPI

from notiflow.routers import auth, notifications, users

app = FastAPI(title="notiflow")
app.include_router(auth.router)
app.include_router(users.router)
app.include_router(notifications.router)
