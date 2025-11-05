from datetime import datetime
from fastapi import FastAPI, Request, Form, Depends,Query
from fastapi.templating import Jinja2Templates
from fastapi.responses import RedirectResponse
import models, crud, schemas
from database import get_db, engine
from routers import router as contacts_router
from sqlalchemy.ext.asyncio import AsyncSession

app = FastAPI(title="Contacts API")
app.include_router(contacts_router)

# створити таблиці при старті (замість повноцінних міграцій)
@app.on_event("startup")
async def on_startup():
    async with engine.begin() as conn:
        await conn.run_sync(models.Base.metadata.create_all)



templates = Jinja2Templates(directory="templates")

# 🏠 Головна сторінка зі списком контактів
@app.get("/")
# async def read_contacts(request: Request, db: AsyncSession = Depends(get_db)):
#     contacts = await crud.list_contacts(db)
#     return templates.TemplateResponse(
#         "contacts.html", {"request": request, "contacts": contacts}
#     )

async def read_contacts(
    request: Request,
    q: str | None = Query(None, description="Пошук за іменем, прізвищем або email"),
    db: AsyncSession = Depends(get_db),
):
    if q:
        contacts = await crud.search_contacts(db, q)
    else:
        contacts = await crud.list_contacts(db)
    return templates.TemplateResponse(
        "contacts.html", {"request": request, "contacts": contacts, "query": q or ""}
    )


# ➕ Форма для додавання контакту
@app.get("/add")
async def add_contact_form(request: Request):
    return templates.TemplateResponse("add_contact.html", {"request": request})


# 📤 Обробка POST-запиту з форми
@app.post("/add")
async def create_contact(
    request: Request,
    first_name: str = Form(...),
    last_name: str = Form(...),
    email: str = Form(...),
    phone: str = Form(...),
    birthday: str = Form(...),
    information: str = Form(None),
    db: AsyncSession = Depends(get_db),
):
    dob = None
    if birthday:
        dob = datetime.strptime(birthday, "%Y-%m-%d").date()
        
    data = schemas.ContactCreate(
        first_name=first_name,
        last_name=last_name,
        email=email,
        phone=phone,
        date_of_birth=dob,
        information=information,
    )
    await crud.create_contact(db, data)
    return RedirectResponse("/", status_code=303)

# ✏️ Форма редагування
@app.get("/edit/{contact_id}")
async def edit_contact_form(request: Request, contact_id: int, db: AsyncSession = Depends(get_db)):
    contact = await crud.get_contact(db, contact_id)
    if not contact:
        return RedirectResponse("/", status_code=303)
    return templates.TemplateResponse("edit_contact.html", {"request": request, "contact": contact})

@app.post("/edit/{contact_id}")
async def update_contact(
    contact_id: int,
    first_name: str = Form(...),
    last_name: str = Form(...),
    email: str = Form(...),
    phone: str = Form(...),
    date_of_birth: str = Form(...),
    information: str = Form(None),
    db: AsyncSession = Depends(get_db),
):
    dob = None
    if date_of_birth:
        dob = datetime.strptime(date_of_birth, "%Y-%m-%d").date()
    
    data = schemas.ContactCreate(
        first_name=first_name,
        last_name=last_name,
        email=email,
        phone=phone,
        date_of_birth=dob,
        information=information,
    )
    await crud.update_contact(db, contact_id, data)
    return RedirectResponse("/", status_code=303)

# ❌ Видалення контакту
@app.get("/delete/{contact_id}")
async def delete_contact(contact_id: int, db: AsyncSession = Depends(get_db)):
    await crud.delete_contact(db, contact_id)
    return RedirectResponse("/", status_code=303)

# 🎂 API: Дні народження на найближчі 7 днів
@app.get("/birthdays")
async def birthdays_page(request: Request, db: AsyncSession = Depends(get_db)):
    contacts = await crud.upcoming_birthdays(db)
    return templates.TemplateResponse(
        "birthdays.html", {"request": request, "contacts": contacts}
    )

    
