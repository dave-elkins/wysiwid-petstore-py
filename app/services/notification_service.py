class NotificationService:
    def send_adoption_confirmation(self, to: str, pet_name: str) -> None:
        print(f"[NOTIFICATION] Adoption confirmation sent to {to} for pet {pet_name}")

    def send_waitlist_notification(self, pet_id: str, reason: str) -> None:
        print(f"[NOTIFICATION] Waitlist notification for pet {pet_id}: {reason}")
