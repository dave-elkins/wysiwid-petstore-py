from sqlalchemy.orm import Session

from app.concepts.pet import store
from app.concepts.pet.models import PetDB, PetStatus


class TestCreatePet:
    def test_create_pet_success(self, test_session: Session) -> None:
        pet = store.create_pet(
            test_session,
            name="Buddy",
            species="dog",
            breed="Labrador",
            age_years=2.0,
        )
        assert pet.id is not None
        assert pet.name == "Buddy"
        assert pet.species == "dog"
        assert pet.breed == "Labrador"
        assert pet.age_years == 2.0
        assert pet.status == PetStatus.AVAILABLE.value

    def test_create_pet_optional_fields(self, test_session: Session) -> None:
        pet = store.create_pet(
            test_session,
            name="Max",
            species="dog",
            breed=None,
            age_years=None,
        )
        assert pet.breed is None
        assert pet.age_years is None


class TestGetPet:
    def test_get_pet_found(self, test_session: Session, created_pet: PetDB) -> None:
        result = store.get_pet(test_session, created_pet.id)
        assert result is not None
        assert result.id == created_pet.id
        assert result.name == created_pet.name

    def test_get_pet_not_found(self, test_session: Session) -> None:
        result = store.get_pet(test_session, "nonexistent-id")
        assert result is None


class TestGetAllPets:
    def test_get_all_pets_returns_all(self, test_session: Session) -> None:
        store.create_pet(
            test_session, name="Pet1", species="dog", breed=None, age_years=None
        )
        store.create_pet(
            test_session, name="Pet2", species="cat", breed=None, age_years=None
        )

        pets = store.get_all_pets(test_session)
        assert len(pets) == 2

    def test_get_all_pets_filters_by_status(self, test_session: Session) -> None:
        pet1 = store.create_pet(
            test_session, name="Pet1", species="dog", breed=None, age_years=None
        )
        pet2 = store.create_pet(
            test_session, name="Pet2", species="cat", breed=None, age_years=None
        )
        store.set_pet_status(test_session, pet2.id, PetStatus.UNAVAILABLE)

        available = store.get_all_pets(test_session, status=PetStatus.AVAILABLE)
        assert len(available) == 1
        assert available[0].name == "Pet1"


class TestSetPetStatus:
    def test_set_pet_status_success(
        self, test_session: Session, created_pet: PetDB
    ) -> None:
        result = store.set_pet_status(
            test_session, created_pet.id, PetStatus.UNAVAILABLE
        )
        assert result is not None
        assert result.status == PetStatus.UNAVAILABLE.value

    def test_set_pet_status_not_found(self, test_session: Session) -> None:
        result = store.set_pet_status(
            test_session, "nonexistent-id", PetStatus.UNAVAILABLE
        )
        assert result is None


class TestDeletePet:
    def test_delete_pet_success(
        self, test_session: Session, created_pet: PetDB
    ) -> None:
        result = store.delete_pet(test_session, created_pet.id)
        assert result is True

        deleted_pet = store.get_pet(test_session, created_pet.id)
        assert deleted_pet is None

    def test_delete_pet_not_found(self, test_session: Session) -> None:
        result = store.delete_pet(test_session, "nonexistent-id")
        assert result is False
