from sqlalchemy.orm import Session
from sqlalchemy import select, or_
from datetime import date, timedelta
from . import models, schemas

def create_contact(db: Session, data: schemas.ContactCreate) -> models.Contact:

    """
    Створює новий контакт у базі даних.

    :param db: Сесія SQLAlchemy.
    :param data: Дані для створення контакту (Pydantic-схема).
    :return: Створений контакт (ORM-об'єкт).
    """

    contact = models.Contact(**data.model_dump())
    db.add(contact)
    db.commit()
    db.refresh(contact)
    return contact

def get_contact(db: Session, contact_id: int) -> models.Contact | None:

    """
    Повертає контакт за його ідентифікатором.

    :param db: Сесія SQLAlchemy.
    :param contact_id: Унікальний ID контакту.
    :return: Об'єкт Contact або None, якщо не знайдено.
    """

    return db.get(models.Contact, contact_id)

def list_contacts(
    db: Session,
    first_name: str | None = None,
    last_name: str | None = None,
    email: str | None = None,
    skip: int = 0,
    limit: int = 100,
) -> list[models.Contact]:
    
    """
    Повертає список контактів з можливістю фільтрації.

    :param db: Сесія SQLAlchemy.
    :param first_name: Фільтр за ім'ям (частковий збіг).
    :param last_name: Фільтр за прізвищем.
    :param email: Фільтр за email.
    :param skip: Кількість записів для пропуску (пагінація).
    :param limit: Максимальна кількість записів.
    :return: Список об'єктів Contact.
    """

    stmt = select(models.Contact)
    if any([first_name, last_name, email]):
        filters = []
        if first_name:
            filters.append(models.Contact.first_name.ilike(f"%{first_name}%"))
        if last_name:
            filters.append(models.Contact.last_name.ilike(f"%{last_name}%"))
        if email:
            filters.append(models.Contact.email.ilike(f"%{email}%"))
        stmt = stmt.where(or_(*filters))
    stmt = stmt.offset(skip).limit(limit)
    return list(db.scalars(stmt).all())

def update_contact(db: Session, contact: models.Contact, data: schemas.ContactUpdate) -> models.Contact:
    for field, value in data.model_dump(exclude_unset=True).items():

        """
    Оновлює дані існуючого контакту.

    :param db: Сесія SQLAlchemy.
    :param contact: Об'єкт Contact, який треба оновити.
    :param data: Дані для оновлення (Pydantic-схема).
    :return: Оновлений об'єкт Contact.
    """
        
        setattr(contact, field, value)
    db.add(contact)
    db.commit()
    db.refresh(contact)
    return contact

def delete_contact(db: Session, contact: models.Contact) -> None:
        """
    Видаляє контакт з бази даних.

    :param db: Сесія SQLAlchemy.
    :param contact: Об'єкт Contact, який треба видалити.
    :return: None
    """
        db.delete(contact)
        db.commit()

def birthdays_next_7_days(db: Session) -> list[models.Contact]:
    """
    Видаляє контакт з бази даних.

    :param db: Сесія SQLAlchemy.
    :param contact: Об'єкт Contact, який треба видалити.
    :return: None
    """
    today = date.today()
    end = today + timedelta(days=7)
    contacts = list(db.scalars(select(models.Contact)).all())

    def is_within_next_7_days(bday: date) -> bool:
        this_year = bday.replace(year=today.year)
        if this_year < today:
            this_year = this_year.replace(year=today.year + 1)
        return today <= this_year <= end

    return [c for c in contacts if is_within_next_7_days(c.birthday)]
