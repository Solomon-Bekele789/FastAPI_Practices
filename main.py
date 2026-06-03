from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()

# ---- Pydantic Model ----
# This defines what data looks like
# Remember your classes? This IS a class!
class Contact(BaseModel):
    name: str
    phone: str
    email: str

# In-memory storage for now
contacts = []

# ---- GET endpoints ----
@app.get("/")
def home():
    return {"message": "Hello Solomon! Your API is alive 🚀"}

@app.get("/contacts")
def get_contacts():
    if len(contacts) == 0:
        return {"message": "No contacts yet!"}
    return {"contacts": contacts}

@app.get("/contacts/{name}")
def get_contact(name: str):
    for contact in contacts:
        if contact["name"].lower() == name.lower():
            return {"contact": contact}
    return {"error": f"Contact '{name}' not found!"}

# ---- POST endpoint ----
@app.post("/contacts")
def add_contact(contact: Contact):
    contacts.append(contact.dict())
    return {
        "message": f"✅ Contact '{contact.name}' added!",
        "contact": contact
    }

# ---- DELETE endpoint ----
@app.delete("/contacts/{name}")
def delete_contact(name: str):
    for i, contact in enumerate(contacts):
        if contact["name"].lower() == name.lower():
            contacts.pop(i)
            return {"message": f"🗑️ Contact '{name}' deleted!"}
    return {"error": f"Contact '{name}' not found!"}
# ---- PUT endpoint — update existing contact ----
@app.put("/contacts/{name}")
def update_contact(name: str, updated: Contact):
    for i, contact in enumerate(contacts):
        if contact["name"].lower() == name.lower():
            contacts[i] = updated.dict()
            return {
                "message": f"✅ Contact '{name}' updated!",
                "contact": updated
            }
    return {"error": f"Contact '{name}' not found!"}