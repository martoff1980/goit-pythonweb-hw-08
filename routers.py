from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
import crud, schemas
from database import get_db

router = APIRouter(prefix="/contacts", tags=["contacts"])

@router.post("/", response_model=schemas.ContactInDB, status_code=status.HTTP_201_CREATED)
async def create_contact(contact: schemas.ContactCreate, db: AsyncSession = Depends(get_db)):
    try:
        return await crud.create_contact(db, contact)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/", response_model=List[schemas.ContactInDB])
async def list_contacts(first_name: Optional[str] = None, last_name: Optional[str] = None, email: Optional[str] = None, db: AsyncSession = Depends(get_db)):
    return await crud.list_contacts(db, first_name, last_name, email)

@router.get("/{contact_id}", response_model=schemas.ContactInDB)
async def get_contact(contact_id: int, db: AsyncSession = Depends(get_db)):
    contact = await crud.get_contact(db, contact_id)
    if not contact:
        raise HTTPException(status_code=404, detail="Contact not found")
    return contact

@router.put("/{contact_id}", response_model=schemas.ContactInDB)
async def update_contact(contact_id: int, contact: schemas.ContactUpdate, db: AsyncSession = Depends(get_db)):
    updated = await crud.update_contact(db, contact_id, contact)
    if not updated:
        raise HTTPException(status_code=404, detail="Contact not found")
    return updated

@router.delete("/{contact_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_contact(contact_id: int, db: AsyncSession = Depends(get_db)):
    ok = await crud.delete_contact(db, contact_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Contact not found")

@router.get("/birthdays/upcoming", response_model=List[schemas.ContactInDB])
async def birthdays_upcoming(days: int = 7, db: AsyncSession = Depends(get_db)):
    return await crud.upcoming_birthdays(db, days)
