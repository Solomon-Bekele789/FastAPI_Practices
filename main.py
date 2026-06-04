from fastapi import FastAPI, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session
import models
from database import engine, SessionLocal

# Create database tables automatically
models.Base.metadata.create_all(bind=engine)

app = FastAPI()

# ---- Pydantic schema ----
class ContactSchema(BaseModel):
    name: str
    phone: str
    email: str

# ---- Database session ----
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# ---- CRUD Endpoints ----

@app.get("/")
def home():
    return {"message": "Hello Solomon! Your API is alive 🚀"}

@app.get("/contacts")
def get_contacts(db: Session = Depends(get_db)):
    contacts = db.query(models.Contact).all()
    if len(contacts) == 0:
        return {"message": "No contacts yet!"}
    return {"contacts": contacts}

@app.get("/contacts/{name}")
def get_contact(name: str, db: Session = Depends(get_db)):
    contact = db.query(models.Contact).filter(
        models.Contact.name == name
    ).first()
    if not contact:
        raise HTTPException(status_code=404, detail=f"Contact '{name}' not found!")
    return {"contact": contact}

@app.post("/contacts")
def add_contact(contact: ContactSchema, db: Session = Depends(get_db)):
    # Check if contact already exists
    existing = db.query(models.Contact).filter(
        models.Contact.name == contact.name
    ).first()
    if existing:
        raise HTTPException(status_code=400, detail=f"Contact '{contact.name}' already exists!")
    new_contact = models.Contact(
        name=contact.name,
        phone=contact.phone,
        email=contact.email
    )
    db.add(new_contact)
    db.commit()
    db.refresh(new_contact)
    return {"message": f"✅ Contact '{contact.name}' saved!", "contact": new_contact}

@app.put("/contacts/{name}")
def update_contact(name: str, updated: ContactSchema, db: Session = Depends(get_db)):
    contact = db.query(models.Contact).filter(
        models.Contact.name == name
    ).first()
    if not contact:
        raise HTTPException(status_code=404, detail=f"Contact '{name}' not found!")
    contact.name = updated.name
    contact.phone = updated.phone
    contact.email = updated.email
    db.commit()
    db.refresh(contact)
    return {"message": f"✅ Contact '{name}' updated!", "contact": contact}

@app.delete("/contacts/{name}")
def delete_contact(name: str, db: Session = Depends(get_db)):
    contact = db.query(models.Contact).filter(
        models.Contact.name == name
    ).first()
    if not contact:
        raise HTTPException(status_code=404, detail=f"Contact '{name}' not found!")
    db.delete(contact)
    db.commit()
    return {"message": f"🗑️ Contact '{name}' deleted!"}