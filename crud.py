from sqlalchemy import select, or_, update, delete
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import date, datetime, timedelta
from models import Contact
from schemas import ContactCreate, ContactUpdate
from typing import List, Optional

async def create_contact(db: AsyncSession, contact: ContactCreate) -> Contact:
    db_obj = Contact(**contact.dict())
    db.add(db_obj)
    try:
        await db.commit()
        await db.refresh(db_obj)
    except IntegrityError:
        await db.rollback()
        raise
    return db_obj

async def get_contact(db: AsyncSession, contact_id: int) -> Optional[Contact]:
    result = await db.execute(select(Contact).where(Contact.id == contact_id))
    return result.scalars().first()

async def list_contacts(db: AsyncSession, first_name: Optional[str] = None, last_name: Optional[str] = None, email: Optional[str] = None) -> List[Contact]:
    q = select(Contact)
    conditions = []
    if first_name:
        conditions.append(Contact.first_name.ilike(f"%{first_name}%"))
    if last_name:
        conditions.append(Contact.last_name.ilike(f"%{last_name}%"))
    if email:
        conditions.append(Contact.email.ilike(f"%{email}%"))
    if conditions:
        q = q.where(or_(*conditions))
    result = await db.execute(q.order_by(Contact.last_name, Contact.first_name))
    return result.scalars().all()

async def update_contact(db: AsyncSession, contact_id: int, contact: ContactUpdate) -> Optional[Contact]:
    stmt = select(Contact).where(Contact.id == contact_id)
    res = await db.execute(stmt)
    db_obj = res.scalars().first()
    if not db_obj:
        return None
    for field, value in contact.dict(exclude_unset=True).items():
        setattr(db_obj, field, value)
    db.add(db_obj)
    await db.commit()
    await db.refresh(db_obj)
    return db_obj

async def delete_contact(db: AsyncSession, contact_id: int) -> bool:
    stmt = select(Contact).where(Contact.id == contact_id)
    res = await db.execute(stmt)
    db_obj = res.scalars().first()
    if not db_obj:
        return False
    await db.delete(db_obj)
    await db.commit()
    return True


async def search_contacts(db: AsyncSession, query: str):
    like = f"%{query.lower()}%"
    result = await db.execute(
        select(Contact).where(
            or_(
                Contact.first_name.ilike(like),
                Contact.last_name.ilike(like),
                Contact.email.ilike(like),
            )
        )
    )
    return result.scalars().all()


async def upcoming_birthdays(db: AsyncSession, days: int = 7) -> List[Contact]:
    
    # Вибірка всіх контактів
    result = await db.execute(select(Contact))
    contacts = result.scalars().all()

    today = date.today()
    next_week = today + timedelta(days=days)

    # Фільтруємо на Python
    upcoming = []
    
    for contact in contacts:
        if not contact.date_of_birth:
            continue

        # День народження цього року
        bday_this_year = contact.date_of_birth.replace(year=today.year)

        # Якщо вже минув, то наступного року
        if bday_this_year < today:
            bday_this_year = bday_this_year.replace(year=today.year + 1)

        # Інтервал між сьогодні і через 7 днів
        if today <= bday_this_year <= next_week:
            upcoming.append((bday_this_year, contact))
        
    # Сортуання за найближчою датою народження
    upcoming.sort(key=lambda x: x[0])

    # Повертання тільки контакти (без дати)
    return [contact for _, contact in upcoming]
