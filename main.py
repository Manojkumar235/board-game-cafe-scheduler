from data import CafeInventory
from booking import ReservationManager
from manage import BookingManager
from billing import BillingService
from utils import InputValidator


class CafeSchedulerApp:
    """Main CLI application composing inventory, reservation, and booking managers."""

    def __init__(self):
        self.inventory = CafeInventory.default()
        self.bookings = ReservationManager.seed_initial_bookings(self.inventory)
        self.reservation_manager = ReservationManager(self.inventory, self.bookings)
        self.booking_manager = BookingManager(self.inventory, self.bookings)

    def run(self) -> None:
        while True:
            print("\n==========================================")
            print("      BOARD GAME CAFÉ SCHEDULER")
            print("==========================================")
            print("1. View Tables & Available Board Games")
            print("2. Create New Reservation")
            print("3. Modify / Swap Game / Checkout / Cancel")
            print("4. View Receipts & Revenue Summary")
            print("5. Exit")
            print("==========================================")

            choice = InputValidator.get_valid_int("Select an option (1-5): ", 1, 5)

            if choice == 1:
                self.inventory.view_all_tables()
                self.inventory.view_all_games()
            elif choice == 2:
                self.reservation_manager.create_booking()
            elif choice == 3:
                self.booking_manager.manage_booking()
            elif choice == 4:
                BillingService.view_billing_and_receipts(self.bookings)
            elif choice == 5:
                print("Closing Board Game Café Scheduler. Goodbye!")
                break


if __name__ == "__main__":
    app = CafeSchedulerApp()
    app.run()