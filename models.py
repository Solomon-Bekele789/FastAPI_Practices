from database import Base
from sqlalchemy import Column, Integer, String

class Contact(Base):
    __tablename__ = "contacts"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True)
    phone = Column(String)
    email = Column(String)