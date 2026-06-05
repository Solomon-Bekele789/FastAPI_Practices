from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm  # ← add this import
from sqlalchemy.orm import Session
import models
from database import engine, SessionLocal
from schemas import UserRegister, TokenResponse, ContactSchema
from auth import (
    hash_password, verify_password,
    create_access_token, get_current_user, get_db
)

models.Base.metadata.create_all(bind=engine)
app = FastAPI(title="Solomon's API", version="1.0")

@app.get("/")
def home():
    return {"message": "Solomon's API 🚀", "docs": "Visit /docs to test all endpoints"}

@app.post("/auth/register", status_code=201)
def register(user: UserRegister, db: Session = Depends(get_db)):
    existing = db.query(models.User).filter(
        models.User.username == user.username
    ).first()
    if existing:
        raise HTTPException(status_code=400, detail="Username already taken!")
    new_user = models.User(
        username=user.username,
        email=user.email,
        hashed_password=hash_password(user.password)
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return {"message": f"✅ Welcome {user.username}! Account created."}

# ← Fixed — now accepts form data from /docs Authorize button
@app.post("/auth/login", response_model=TokenResponse)
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    db_user = db.query(models.User).filter(
        models.User.username == form_data.username
    ).first()
    if not db_user or not verify_password(form_data.password, db_user.hashed_password):
        raise HTTPException(
            status_code=401,
            detail="❌ Wrong username or password!"
        )
    token = create_access_token(data={"sub": db_user.username})
    return {"access_token": token, "token_type": "bearer"}

@app.get("/me")
def get_my_profile(current_user=Depends(get_current_user)):
    return {
        "id": current_user.id,
        "username": current_user.username,
        "email": current_user.email,
        "message": "You are logged in! 🎉"
    }

@app.get("/contacts")
def get_contacts(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    contacts = db.query(models.Contact).all()
    if len(contacts) == 0:
        return {"message": "No contacts yet!"}
    return {"contacts": contacts}

@app.post("/contacts", status_code=201)
def add_contact(
    contact: ContactSchema,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    existing = db.query(models.Contact).filter(
        models.Contact.name == contact.name
    ).first()
    if existing:
        raise HTTPException(status_code=400, detail="Contact already exists!")
    new_contact = models.Contact(
        name=contact.name,
        phone=contact.phone,
        email=contact.email
    )
    db.add(new_contact)
    db.commit()
    db.refresh(new_contact)
    return {"message": f"✅ Contact '{contact.name}' saved!", "contact": new_contact}

@app.delete("/contacts/{name}")
def delete_contact(
    name: str,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    contact = db.query(models.Contact).filter(
        models.Contact.name == name
    ).first()
    if not contact:
        raise HTTPException(status_code=404, detail="Contact not found!")
    db.delete(contact)
    db.commit()
    return {"message": f"🗑️ '{name}' deleted!"}