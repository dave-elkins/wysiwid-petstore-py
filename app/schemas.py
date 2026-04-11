from pydantic import BaseModel


class PetCreate(BaseModel):
    name: str
    species: str


class PetUpdate(BaseModel):
    name: str | None = None
    species: str | None = None
    available: bool | None = None


class PetResponse(BaseModel):
    id: str
    name: str
    species: str
    available: bool

    model_config = {"from_attributes": True}


class AdoptionRequest(BaseModel):
    adopter_name: str
    adopter_email: str


class AdoptionResponse(BaseModel):
    id: str
    pet_id: str
    adopter_name: str
    adopter_email: str

    model_config = {"from_attributes": True}
