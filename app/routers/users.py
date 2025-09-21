from fastapi import APIRouter, Depends, UploadFile, File
from sqlalchemy.orm import Session
from app import models, schemas
from app.db import get_db
from app.access import get_current_user
from app.services.cloud_service import upload_avatar
from app.services.rate_limit import limiter, ME_LIMIT
from fastapi import Request
router = APIRouter(prefix="/users", tags=["users"])


@router.get("/me", response_model=schemas.UserOut)
@limiter.limit(ME_LIMIT)
def read_me(request: Request, current_user: models.User = Depends(get_current_user)):
    """
    Повертає дані поточного автентифікованого користувача.

    - Використовує токен доступу для визначення користувача.
    - Має обмеження за кількістю запитів (rate limit).

    :param request: Об'єкт HTTP-запиту (використовується для rate limiting).
    :param current_user: Поточний користувач, отриманий через залежність get_current_user.
    :return: Дані користувача у форматі UserOut.
    """

    return current_user


@router.post("/avatar", response_model=schemas.UserOut)
def update_avatar(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    """
    Оновлює аватар користувача.

    - Приймає файл зображення.
    - Тимчасово зберігає його на диск.
    - Завантажує у хмарне сховище (через upload_avatar).
    - Оновлює поле avatar_url у користувача.
    - Видаляє тимчасовий файл.

    :param file: Завантажений файл (зображення).
    :param db: Сесія SQLAlchemy для роботи з базою даних.
    :param current_user: Поточний користувач, який оновлює свій аватар.
    :return: Оновлений користувач з новим avatar_url.
    """
    import tempfile, shutil, os

    with tempfile.NamedTemporaryFile(delete=False) as tmp:
        
        shutil.copyfileobj(file.file, tmp)
        tmp_path = tmp.name

    url = upload_avatar(tmp_path)
    os.remove(tmp_path)

    current_user.avatar_url = url
    db.add(current_user)
    db.commit()
    db.refresh(current_user)
    return current_user
