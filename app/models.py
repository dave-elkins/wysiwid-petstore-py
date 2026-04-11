from sqlalchemy import Column, String

from app.database import Base


class Adoption(Base):
    __tablename__ = "adoptions"
    id = Column(String, primary_key=True)
    pet_id = Column(String)
    adopter_name = Column(String)
    adopter_email = Column(String)
