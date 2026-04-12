from sqlalchemy.orm import Session

from app.concepts.adoption import store


class TestCreateAdoption:
    def test_create_adoption_success(self, test_session: Session, created_pet) -> None:
        adoption = store.create_adoption(
            test_session,
            pet_id=created_pet.id,
            adopter_name="John Doe",
            adopter_email="john@example.com",
        )
        assert adoption.id is not None
        assert adoption.pet_id == created_pet.id
        assert adoption.adopter_name == "John Doe"
        assert adoption.adopter_email == "john@example.com"
        assert adoption.adopted_at is not None

    def test_create_adoption_multiple(self, test_session: Session) -> None:
        from app.concepts.pet import store as pet_store

        pet1 = pet_store.create_pet(
            test_session, name="Pet1", species="dog", breed=None, age_years=None
        )
        pet2 = pet_store.create_pet(
            test_session, name="Pet2", species="cat", breed=None, age_years=None
        )

        adoption1 = store.create_adoption(
            test_session, pet_id=pet1.id, adopter_name="Alice", adopter_email="a@ex.com"
        )
        adoption2 = store.create_adoption(
            test_session, pet_id=pet2.id, adopter_name="Bob", adopter_email="b@ex.com"
        )

        assert adoption1.id != adoption2.id
        assert adoption1.pet_id != adoption2.pet_id


class TestGetAdoption:
    def test_get_adoption_found(self, test_session: Session, created_pet) -> None:
        adoption = store.create_adoption(
            test_session,
            pet_id=created_pet.id,
            adopter_name="Jane Doe",
            adopter_email="jane@example.com",
        )

        result = store.get_adoption(test_session, adoption.id)
        assert result is not None
        assert result.id == adoption.id
        assert result.pet_id == created_pet.id

    def test_get_adoption_not_found(self, test_session: Session) -> None:
        result = store.get_adoption(test_session, "nonexistent-id")
        assert result is None
