from fastapi import Depends, HTTPException

from app.auth import get_user
from app.models.user import User


ROLE_LEVELS = {'student': 1, 'teacher': 2}

def require_user(user: User | None = Depends(get_user)):
    if user is None:
        raise HTTPException(status_code=401, detail='Unauthorized')
    return user
    

def require_role(role_required):
    def checker(user: User = Depends(require_user)):
        if ROLE_LEVELS[user.role] < ROLE_LEVELS[role_required]:
            raise HTTPException(
                status_code=403,
                detail={ 
                    "message": f'Forbidden. You need {role_required} role',
                    "needed_role": role_required
                }
            )
        return user

    return checker
    