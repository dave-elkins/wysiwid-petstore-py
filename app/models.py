from sqlalchemy import Boolean, Column, String

from app.database import Base


class Pet(Base):
    __tablename__ = "pets"
    id = Column(String, primary_key=True)
    name = Column(String)
    species = Column(String)
    available = Column(Boolean, default=True)


class Adoption(Base):
    __tablename__ = "adoptions"
    id = Column(String, primary_key=True)
    pet_id = Column(String)
    adopter_name = Column(String)
    adopter_email = Column(String)
