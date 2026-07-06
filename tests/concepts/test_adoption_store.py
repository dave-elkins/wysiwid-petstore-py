from sqlalchemy.orm import Session

from app.concepts.adoption import store
from app.concepts.reservation import store as reservation_store


class TestCreateAdoption:
    def test_create_adoption_success(self, test_session: Session, created_pet) -> None:
        reservation = reservation_store.create_reservation(
            test_session,
            pet_id=created_pet.id,
            customer_name="John Doe",
            customer_email="john@example.com",
        )
        adoption = store.create_adoption(
            test_session,
            reservation_id=reservation.id,
            pet_id=created_pet.id,
            adopter_name="John Doe",
            adopter_email="john@example.com",
        )
        assert adoption.id is not None
        assert adoption.reservation_id == reservation.id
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
        res1 = reservation_store.create_reservation(
            test_session,
            pet_id=pet1.id,
            customer_name="Alice",
            customer_email="a@ex.com",
        )
        res2 = reservation_store.create_reservation(
            test_session,
            pet_id=pet2.id,
            customer_name="Bob",
            customer_email="b@ex.com",
        )

        adoption1 = store.create_adoption(
            test_session,
            reservation_id=res1.id,
            pet_id=pet1.id,
            adopter_name="Alice",
            adopter_email="a@ex.com",
        )
        adoption2 = store.create_adoption(
            test_session,
            reservation_id=res2.id,
            pet_id=pet2.id,
            adopter_name="Bob",
            adopter_email="b@ex.com",
        )

        assert adoption1.id != adoption2.id
        assert adoption1.reservation_id != adoption2.reservation_id


class TestGetAdoption:
    def test_get_adoption_found(self, test_session: Session, created_pet) -> None:
        reservation = reservation_store.create_reservation(
            test_session,
            pet_id=created_pet.id,
            customer_name="Jane Doe",
            customer_email="jane@example.com",
        )
        adoption = store.create_adoption(
            test_session,
            reservation_id=reservation.id,
            pet_id=created_pet.id,
            adopter_name="Jane Doe",
            adopter_email="jane@example.com",
        )

        result = store.get_adoption(test_session, adoption.id)
        assert result is not None
        assert result.id == adoption.id
        assert result.pet_id == created_pet.id
        assert result.reservation_id == reservation.id

    def test_get_adoption_not_found(self, test_session: Session) -> None:
        result = store.get_adoption(test_session, "nonexistent-id")
        assert result is None


class TestGetRecent:
    def test_get_recent_returns_most_recent_first(self, test_session: Session) -> None:
        from app.concepts.pet import store as pet_store

        pet = pet_store.create_pet(
            test_session, name="Pet", species="dog", breed=None, age_years=None
        )
        res1 = reservation_store.create_reservation(
            test_session,
            pet_id=pet.id,
            customer_name="Old",
            customer_email="old@x.com",
        )
        res2 = reservation_store.create_reservation(
            test_session,
            pet_id=pet.id,
            customer_name="New",
            customer_email="new@x.com",
        )

        old = store.create_adoption(
            test_session,
            reservation_id=res1.id,
            pet_id=pet.id,
            adopter_name="Old",
            adopter_email="old@x.com",
        )
        new = store.create_adoption(
            test_session,
            reservation_id=res2.id,
            pet_id=pet.id,
            adopter_name="New",
            adopter_email="new@x.com",
        )

        recent = store.get_recent(test_session, limit=5)

        assert len(recent) >= 2
        assert recent[0].id == new.id
        assert recent[1].id == old.id

    def test_get_recent_respects_limit(self, test_session: Session) -> None:
        from app.concepts.pet import store as pet_store

        pet = pet_store.create_pet(
            test_session, name="Pet", species="dog", breed=None, age_years=None
        )

        for i in range(5):
            res = reservation_store.create_reservation(
                test_session,
                pet_id=pet.id,
                customer_name=f"User{i}",
                customer_email=f"u{i}@x.com",
            )
            store.create_adoption(
                test_session,
                reservation_id=res.id,
                pet_id=pet.id,
                adopter_name=f"User{i}",
                adopter_email=f"u{i}@x.com",
            )

        recent = store.get_recent(test_session, limit=3)
        assert len(recent) == 3

    def test_get_recent_empty(self, test_session: Session) -> None:
        recent = store.get_recent(test_session, limit=5)
        assert recent == []
