class BillingService:
    """Handles itemized receipt generation and café revenue summaries..."""

    @staticmethod
    def print_receipt(booking) -> None:
        cover_cost = booking.group_size * booking.COVER_RATE_PER_PERSON * booking.hours
        game_cost = booking.game.hourly_rate * booking.hours
        raw_subtotal = cover_cost + game_cost
        discount = (raw_subtotal - booking.total_charge) if booking.status != "Cancelled" else 0.0

        print("\n==========================================")
        print("         BOARD GAME CAFÉ RECEIPT")
        print("==========================================")
        print(f"Booking ID    : {booking.booking_id}")
        print(f"Customer      : {booking.customer_name}")
        print(f"Status        : {booking.status}")
        print(f"Table / Group : {booking.table.table_id} ({booking.group_size} players)")
        print(f"Game Rented   : {booking.game.title} ({booking.game.game_id})")
        print(f"Duration      : {booking.hours} hrs")
        print("-" * 42)
        print(f"Table Cover (₹50 x {booking.group_size} x {booking.hours}h) : ₹{cover_cost:.2f}")
        print(f"Game Rental (₹{booking.game.hourly_rate:.0f} x {booking.hours}h)    : ₹{game_cost:.2f}")
        if discount > 0:
            print(f"4+ Hr Marathon Discount (10%)  : -₹{discount:.2f}")
        print("-" * 42)
        print(f"TOTAL AMOUNT                   : ₹{booking.total_charge:.2f}")
        print("==========================================")

    @classmethod
    def view_billing_and_receipts(cls, bookings: list) -> None:
        if not bookings:
            print("\nNo bookings recorded yet.")
            return

        print("\n--- ALL BOOKINGS & REVENUE SUMMARY ---")
        print(f"{'ID':<6} {'Customer':<18} {'Table':<6} {'Game':<6} {'Hrs':<5} {'Charge':<10} {'Status':<10}")
        print("-" * 68)

        completed_revenue = 0.0
        active_revenue = 0.0

        for b in bookings:
            print(
                f"{b.booking_id:<6} {b.customer_name:<18} {b.table.table_id:<6} "
                f"{b.game.game_id:<6} {b.hours:<5.1f} ₹{b.total_charge:<9.2f} {b.status:<10}"
            )
            if b.status == "Completed":
                completed_revenue += b.total_charge
            elif b.status == "Active":
                active_revenue += b.total_charge

        print("-" * 68)
        print(f"Collected Revenue (Completed) : ₹{completed_revenue:.2f}")
        print(f"Pending Revenue (Active)      : ₹{active_revenue:.2f}")

        choice = input("\nEnter a Booking ID to view receipt (or press Enter to go back): ").strip()
        if choice:
            booking = next((b for b in bookings if b.matches_id(choice)), None)
            if booking:
                cls.print_receipt(booking)
            else:
                print("Booking ID not found.")
