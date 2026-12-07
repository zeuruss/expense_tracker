from fastapi import Depends, HTTPException

from app.auth import get_current_user
from app.models.users import User

ROLE_LEVELS = {"user": 1, "admin": 2}

def require_user(user: User | None = Depends(get_current_user)):
    if user is None:
        raise HTTPException(status_code=401, detail="Unauthorized")
    return user

def require_role(min_role):
    def checker(user: User = Depends(require_user)):
        if ROLE_LEVELS[user.role] < ROLE_LEVELS[min_role]:
            raise HTTPException(status_code=403, detail="Forbidden")
        return user
    return checker
