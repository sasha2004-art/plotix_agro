from fastapi import APIRouter, Depends
import schemas
from auth import get_current_user

router = APIRouter(
    prefix="/users",
    tags=["Users"]
)

@router.get("/me", response_model=schemas.UserOut)
def read_users_me(current_user: schemas.UserOut = Depends(get_current_user)):
    """
    Возвращает данные о текущем авторизованном пользователе.
    """
    return current_user