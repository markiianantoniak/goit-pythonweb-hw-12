from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from ..db import get_db
from .. import schemas, crud, models
from app.dependencies import require_admin  
router = APIRouter(prefix="/contacts", tags=["contacts"])

@router.post("", response_model=schemas.ContactOut, status_code=status.HTTP_201_CREATED)
def create_contact(payload: schemas.ContactCreate, db: Session = Depends(get_db)):
    """
    Створює новий контакт.

    :param payload: Дані для створення контакту (ім'я, прізвище, email, дата народження).
    :param db: Сесія SQLAlchemy.
    :return: Створений контакт.
    """

    return crud.create_contact(db, payload)

@router.get("", response_model=list[schemas.ContactOut])
def list_contacts(
    first_name: str | None = Query(None, description="Пошук за ім’ям (частковий збіг)"),
    last_name: str | None = Query(None, description="Пошук за прізвищем (частковий збіг)"),
    email: str | None = Query(None, description="Пошук за email (частковий збіг)"),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db),
):
    """
    Повертає список контактів з можливістю фільтрації та пагінації.

    :param first_name: Фільтр за ім'ям.
    :param last_name: Фільтр за прізвищем.
    :param email: Фільтр за email.
    :param skip: Кількість записів для пропуску.
    :param limit: Максимальна кількість записів.
    :param db: Сесія SQLAlchemy.
    :return: Список контактів.
    """

    return crud.list_contacts(db, first_name, last_name, email, skip, limit)

@router.get("/{contact_id}", response_model=schemas.ContactOut)
def get_contact(contact_id: int, db: Session = Depends(get_db)):
    """
    Повертає контакт за його ID.

    :param contact_id: Унікальний ідентифікатор контакту.
    :param db: Сесія SQLAlchemy.
    :raises HTTPException 404: Якщо контакт не знайдено.
    :return: Об'єкт контакту.
    """
    contact = crud.get_contact(db, contact_id)
    if not contact:
        raise HTTPException(status_code=404, detail="Контакт не знайдено")
    return contact

@router.put("/{contact_id}", response_model=schemas.ContactOut)
def update_contact(contact_id: int, payload: schemas.ContactUpdate, db: Session = Depends(get_db)):
    """
    Оновлює дані контакту.

    :param contact_id: ID контакту, який треба оновити.
    :param payload: Нові дані (ім'я, прізвище, email, дата народження).
    :param db: Сесія SQLAlchemy.
    :raises HTTPException 404: Якщо контакт не знайдено.
    :return: Оновлений контакт.
    """
    contact = crud.get_contact(db, contact_id)
    if not contact:
        raise HTTPException(status_code=404, detail="Контакт не знайдено")
    return crud.update_contact(db, contact, payload)

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.db import get_db
from app import crud
from app.dependencies import require_admin  

router = APIRouter(prefix="/contacts", tags=["contacts"])

@router.delete("/{contact_id}", status_code=status.HTTP_204_NO_CONTENT, dependencies=[Depends(require_admin)])
def delete_contact(contact_id: int, db: Session = Depends(get_db)):
    """
#     Видаляє контакт за його ID при наявноситі прав адміністратора.

#     :param contact_id: Унікальний ідентифікатор контакту.
#     :param db: Сесія SQLAlchemy.
#     :raises HTTPException 404: Якщо контакт не знайдено.
#     :return: Порожня відповідь зі статусом 204.
#     """
    contact = crud.get_contact(db, contact_id)
    if not contact:
        raise HTTPException(status_code=404, detail="Контакт не знайдено")
    crud.delete_contact(db, contact)
    return None


@router.get("/upcoming/birthdays", response_model=list[schemas.ContactOut])
def upcoming_birthdays(db: Session = Depends(get_db)):
    """
    Повертає список контактів, у яких день народження протягом наступних 7 днів.

    :param db: Сесія SQLAlchemy.
    :return: Список контактів з найближчими днями народження.
    """
    return crud.birthdays_next_7_days(db)
    
