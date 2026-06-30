from sqlalchemy.orm import Session

from app.concepts.waitlist import store


class TestCreateEntry:
    def test_create_entry_success(self, test_session: Session) -> None:
        entry = store.create_entry(
            test_session,
            pet_id="pet-1",
            customer_name="Alice",
            customer_email="alice@example.com",
        )
        assert entry.id is not None
        assert entry.pet_id == "pet-1"
        assert entry.customer_name == "Alice"
        assert entry.customer_email == "alice@example.com"
        assert entry.joined_at is not None

    def test_create_entry_multiple(self, test_session: Session) -> None:
        e1 = store.create_entry(
            test_session, pet_id="pet-1", customer_name="Alice", customer_email="a@x.com"
        )
        e2 = store.create_entry(
            test_session, pet_id="pet-2", customer_name="Bob", customer_email="b@x.com"
        )

        assert e1.id != e2.id
        assert e1.pet_id != e2.pet_id


class TestGetAll:
    def test_get_all_returns_all_entries(self, test_session: Session) -> None:
        store.create_entry(
            test_session, pet_id="pet-1", customer_name="A", customer_email="a@x.com"
        )
        store.create_entry(
            test_session, pet_id="pet-2", customer_name="B", customer_email="b@x.com"
        )
        store.create_entry(
            test_session, pet_id="pet-1", customer_name="C", customer_email="c@x.com"
        )

        entries = store.get_all(test_session)
        assert len(entries) == 3

    def test_get_all_empty(self, test_session: Session) -> None:
        entries = store.get_all(test_session)
        assert entries == []


class TestGetByPet:
    def test_get_by_pet_returns_matching(self, test_session: Session) -> None:
        store.create_entry(
            test_session, pet_id="pet-1", customer_name="A", customer_email="a@x.com"
        )
        store.create_entry(
            test_session, pet_id="pet-2", customer_name="B", customer_email="b@x.com"
        )
        store.create_entry(
            test_session, pet_id="pet-1", customer_name="C", customer_email="c@x.com"
        )

        entries = store.get_by_pet(test_session, "pet-1")
        assert len(entries) == 2

    def test_get_by_pet_none(self, test_session: Session) -> None:
        entries = store.get_by_pet(test_session, "nonexistent")
        assert entries == []
