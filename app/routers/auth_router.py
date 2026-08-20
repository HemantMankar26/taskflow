from fastapi import APIRouter
from ..auth import create_access_token

router = APIRouter(tags=["auth"])


@router.post("/token")
def login(username: str = "demo"):
    """
    Simplified demo login (no real user store) - issues a JWT for API access.
    In production this would verify credentials against a users table.
    """
    token = create_access_token(subject=username)
    return {"access_token": token, "token_type": "bearer"}
