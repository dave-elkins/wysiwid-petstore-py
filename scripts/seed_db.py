import argparse
import json
import sys


def seed_database(clear: bool = False) -> None:
    from app.database import SessionLocal, generate_id, init_db
    from app.models import Pet

    init_db()
    db = SessionLocal()

    try:
        if clear:
            deleted = db.query(Pet).delete()
            db.commit()
            print(f"Deleted {deleted} existing pets")

        with open("data/seed.json") as f:
            data = json.load(f)

        for pet_data in data.get("pets", []):
            pet = Pet(
                id=generate_id(),
                name=pet_data["name"],
                species=pet_data["species"],
                available=pet_data.get("available", True),
            )
            db.add(pet)

        db.commit()
        print(f"Seeded {len(data.get('pets', []))} pets")

    except FileNotFoundError:
        print("Error: data/seed.json not found", file=sys.stderr)
        sys.exit(1)
    finally:
        db.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Seed the database with sample data")
    parser.add_argument(
        "--clear",
        action="store_true",
        help="Clear existing data before seeding",
    )
    args = parser.parse_args()

    seed_database(clear=args.clear)
