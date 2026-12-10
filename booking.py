from datetime import datetime
from data import CafeInventory, Table, BoardGame
from billing import BillingService
from utils import InputValidator


class Booking:
    """Composes a Table and a BoardGame to manage a customer's session lifecycle."""

    COVER_RATE_PER_PERSON = 50.0
    MARATHON_THRESHOLD_HRS = 4.0
    MARATHON_DISCOUNT_RATE = 0.10

    def __init__(
        self,
        booking_id: str,
        customer_name: str,
        group_size: int,
        table: Table,
        game: BoardGame,
        hours: float,
        status: str = "Active",
        total_charge: float | None = None,
    ):
        self.booking_id = booking_id.strip().upper()
        self.customer_name = customer_name
        self.group_size = group_size
        self.table = table          # Composition: Booking has-a Table
        self.game = game            # Composition: Booking has-a BoardGame
        self.hours = float(hours)
        self.status = status
        self.created_at = datetime.now().isoformat(timespec="seconds")
        self.updated_at: str | None = None
        self.closed_at: str | None = None
        self._resources_released = status in ("Completed", "Cancelled")
        self.total_charge = (
            round(float(total_charge), 2)
            if total_charge is not None
            else self.calculate_charge(group_size, self.hours, game.hourly_rate)
        )

    @classmethod
    def calculate_charge(cls, group_size: int, hours: float, game_hourly_rate: float) -> float:
        cover = group_size * cls.COVER_RATE_PER_PERSON * hours
        rental = game_hourly_rate * hours
        subtotal = cover + rental
        if hours >= cls.MARATHON_THRESHOLD_HRS:
            subtotal *= (1.0 - cls.MARATHON_DISCOUNT_RATE)
        return round(subtotal, 2)

    @property
    def is_active(self) -> bool:
        return self.status.strip().lower() == "active"

    def matches_id(self, query_id: str) -> bool:
        return bool(query_id) and self.booking_id == query_id.strip().upper()

    def recalculate_total(self) -> None:
        self.total_charge = self.calculate_charge(self.group_size, self.hours, self.game.hourly_rate)

    def update_hours(self, new_hours: float) -> None:
        self.hours = float(new_hours)
        self.recalculate_total()
        self.updated_at = datetime.now().isoformat(timespec="seconds")

    def swap_game(self, new_game: BoardGame) -> None:
        if not new_game.is_available():
            raise ValueError(f"Game '{new_game.title}' has no available copies.")
        self.game.return_copy()
        new_game.checkout_copy()
        self.game = new_game
        self.recalculate_total()
        self.updated_at = datetime.now().isoformat(timespec="seconds")

    def release_resources(self) -> None:
        """Idempotently frees both composed resources."""
        if self._resources_released:
            return
        self.table.release()
        self.game.return_copy()
        self._resources_released = True

    def complete_checkout(self) -> None:
        self.status = "Completed"
        self.closed_at = datetime.now().isoformat(timespec="seconds")
        self.release_resources()

    def cancel(self) -> None:
        self.status = "Cancelled"
        self.total_charge = 0.0
        self.closed_at = datetime.now().isoformat(timespec="seconds")
        self.release_resources()


class ReservationManager:
    """Composes inventory and bookings to create new reservations."""

    def __init__(self, inventory: CafeInventory, bookings: list[Booking]):
        self.inventory = inventory
        self.bookings = bookings

    @staticmethod
    def seed_initial_bookings(inventory: CafeInventory) -> list[Booking]:
        seed_specs = [
            ("B101", "Rohan", 2, "T2", "G1", 2.0, "Active", 360.0),
            ("B102", "Ananya", 4, "T4", "G3", 4.0, "Active", 1188.0),
            ("B103", "Vikram", 3, "T3", "G4", 3.0, "Completed", 750.0),
        ]
        seeded: list[Booking] = []
        for bid, name, size, tid, gid, hrs, status, charge in seed_specs:
            table = inventory.find_table(tid)
            game = inventory.find_game(gid)
            if table and game:
                seeded.append(
                    Booking(bid, name, size, table, game, hrs, status=status, total_charge=charge)
                )
        return seeded

    def next_booking_id(self) -> str:
        return f"B{101 + len(self.bookings)}"

    def create_booking(self) -> Booking | None:
        print("\n--- CREATE NEW RESERVATION ---")
        customer_name = InputValidator.get_valid_customer_name("Customer Name: ")
        group_size = InputValidator.get_valid_int("Group Size (1-8 players): ", 1, 8)
        hours = InputValidator.get_valid_duration("Session Duration in hours (0.5 - 12.0): ", 0.5, 12.0)

        suitable_tables = self.inventory.get_suitable_tables(group_size)
        if not suitable_tables:
            print(f"\nSorry, no available tables can accommodate a group of {group_size}.")
            return None

        suitable_games = self.inventory.get_suitable_games(group_size)
        if not suitable_games:
            print(f"\nSorry, no available board games are suited for {group_size} players.")
            return None

        table_lookup = {t.table_id: t for t in suitable_tables}
        print("\nAvailable Tables for your group:")
        for t in suitable_tables:
            print(f"  - {t.table_id} (Seats up to {t.capacity})")

        selected_table: Table | None = None
        while selected_table is None:
            tid = InputValidator.get_non_empty_string("Enter Table ID to reserve: ").upper()
            selected_table = table_lookup.get(tid)
            if selected_table is None:
                print("Invalid selection. Choose one of the listed Table IDs.")

        game_lookup = {g.game_id: g for g in suitable_games}
        print("\nAvailable Games suited for your group:")
        for g in suitable_games:
            print(
                f"  - {g.game_id}: {g.title} "
                f"({g.min_players}-{g.max_players} players | "
                f"₹{g.hourly_rate:.0f}/hr | {g.available_copies} left)"
            )

        selected_game: BoardGame | None = None
        while selected_game is None:
            gid = InputValidator.get_non_empty_string("Enter Game ID to reserve: ").upper()
            selected_game = game_lookup.get(gid)
            if selected_game is None:
                print("Invalid selection. Choose one of the listed Game IDs.")

        if not selected_table.is_available() or not selected_game.is_available():
            print("\nResource availability changed before confirmation. Booking aborted.")
            return None

        # Atomic reservation commit
        selected_table.reserve()
        selected_game.checkout_copy()

        booking = Booking(
            booking_id=self.next_booking_id(),
            customer_name=customer_name,
            group_size=group_size,
            table=selected_table,
            game=selected_game,
            hours=hours,
        )
        self.bookings.append(booking)

        print(f"\nReservation Confirmed! Booking ID: {booking.booking_id} | Total: ₹{booking.total_charge:.2f}")
        BillingService.print_receipt(booking)
        return booking