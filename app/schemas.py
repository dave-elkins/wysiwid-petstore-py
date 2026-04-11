from pydantic import BaseModel


class AdoptionResponse(BaseModel):
    id: str
    pet_id: str
    adopter_name: str
    adopter_email: str

    model_config = {"from_attributes": True}
