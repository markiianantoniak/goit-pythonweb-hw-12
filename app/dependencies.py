
from fastapi import Depends, HTTPException, status
from app.access import get_current_user
from app.models import User, UserRole

def require_admin(current_user: User = Depends(get_current_user)):
    if current_user.role != UserRole.admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admins only"
        )
    return current_user
