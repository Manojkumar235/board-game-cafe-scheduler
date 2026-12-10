from data import CafeInventory
from booking import Booking
from billing import BillingService
from utils import InputValidator


class BookingManager:
    """Manages active booking modifications, game swaps, checkouts, and cancellations."""

    def __init__(self, inventory: CafeInventory, bookings: list[Booking]):
        self.inventory = inventory
        self.bookings = bookings

    def find_booking(self, booking_id: str) -> Booking | None:
        return next((b for b in self.bookings if b.matches_id(booking_id)), None)

    def manage_booking(self) -> None:
        print("\n--- MANAGE ACTIVE BOOKING ---")
        active_bookings = [b for b in self.bookings if b.is_active]

        if not active_bookings:
            print("There are currently no Active bookings.")
            return

        print("Active Bookings:")
        for b in active_bookings:
            print(
                f"  - {b.booking_id} | {b.customer_name} | "
                f"Table {b.table.table_id} | Game {b.game.game_id} | "
                f"{b.hours} hrs | ₹{b.total_charge:.2f}"
            )

        bid = InputValidator.get_non_empty_string("\nEnter Booking ID to manage: ").upper()
        booking = self.find_booking(bid)

        if not booking:
            print("Booking ID not found.")
            return

        if not booking.is_active:
            print(f"Booking {booking.booking_id} is already '{booking.status}' and cannot be modified.")
            return

        print(f"\nManaging {booking.booking_id} ({booking.customer_name}):")
        print("1. Extend / Update Session Hours")
        print("2. Swap Board Game")
        print("3. Complete Session & Checkout (Release Table & Game)")
        print("4. Cancel Booking (Release Table & Game)")
        print("5. Back to Main Menu")

        action = InputValidator.get_valid_int("Choose an action (1-5): ", 1, 5)

        if action == 5:
            return

        elif action == 1:
            new_hours = InputValidator.get_valid_duration(
                f"Enter new total session hours (current: {booking.hours} hrs, range 0.5 - 12.0): ",
                0.5,
                12.0,
            )
            if new_hours == booking.hours:
                print("New duration is identical to current duration. No changes made.")
                return

            booking.update_hours(new_hours)
            print(f"Updated {booking.booking_id} to {booking.hours} hrs. New Total: ₹{booking.total_charge:.2f}")

        elif action == 2:
            replacement_games = [
                g for g in self.inventory.get_suitable_games(booking.group_size)
                if g.game_id != booking.game.game_id
            ]
            if not replacement_games:
                print("No other available games match this group size.")
                return

            game_lookup = {g.game_id: g for g in replacement_games}
            print("\nAvailable Replacement Games:")
            for g in replacement_games:
                print(f"  - {g.game_id}: {g.title} (₹{g.hourly_rate:.0f}/hr | {g.available_copies} left)")

            new_gid = InputValidator.get_non_empty_string("Enter new Game ID: ").upper()
            new_game = game_lookup.get(new_gid)

            if not new_game or not new_game.is_available():
                print("Invalid or unavailable Game ID selected. Swap cancelled.")
                return

            booking.swap_game(new_game)
            print(f"Swapped game to {new_game.title}. Updated Total: ₹{booking.total_charge:.2f}")

        elif action == 3:
            if not InputValidator.confirm_action(
                f"Confirm checkout for {booking.booking_id} (Total: ₹{booking.total_charge:.2f})?"
            ):
                print("Checkout aborted.")
                return

            booking.complete_checkout()
            print(
                f"\nBooking {booking.booking_id} checked out! "
                f"Table {booking.table.table_id} and Game {booking.game.game_id} are now available."
            )
            BillingService.print_receipt(booking)

        elif action == 4:
            if not InputValidator.confirm_action(
                f"Are you sure you want to cancel booking {booking.booking_id}?"
            ):
                print("Cancellation aborted.")
                return

            booking.cancel()
            print(
                f"\nBooking {booking.booking_id} has been cancelled. "
                f"Table {booking.table.table_id} and Game {booking.game.game_id} are now available."
            )