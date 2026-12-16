class CafeResource:
    """Base class for reservable café assets (Inheritance root)...."""

    def __init__(self, resource_id: str):
        self.resource_id = resource_id.strip().upper()

    def is_available(self) -> bool:
        raise NotImplementedError("Subclasses must implement is_available().")

    def matches_id(self, query_id: str) -> bool:
        return bool(query_id) and self.resource_id == query_id.strip().upper()


class Table(CafeResource):
    """Represents a physical café table with seating capacity."""

    def __init__(self, table_id: str, capacity: int, is_available: bool = True):
        super().__init__(table_id)
        self.capacity = capacity
        self._is_available = is_available

    @property
    def table_id(self) -> str:
        return self.resource_id

    def is_available(self) -> bool:
        return self._is_available

    def can_accommodate(self, group_size: int) -> bool:
        return self.is_available() and self.capacity >= group_size

    def reserve(self) -> None:
        if not self._is_available:
            raise ValueError(f"Table {self.table_id} is already occupied.")
        self._is_available = False

    def release(self) -> None:
        self._is_available = True

    def __str__(self) -> str:
        status = "Available" if self._is_available else "Occupied"
        return f"{self.table_id:<6} {self.capacity:<10} {status:<12}"


class BoardGame(CafeResource):
    """Represents a board game title and its copy inventory."""

    def __init__(
        self,
        game_id: str,
        title: str,
        min_players: int,
        max_players: int,
        total_copies: int,
        available_copies: int,
        hourly_rate: float,
    ):
        super().__init__(game_id)
        self.title = title
        self.min_players = min_players
        self.max_players = max_players
        self.total_copies = total_copies
        self.available_copies = available_copies
        self.hourly_rate = float(hourly_rate)

    @property
    def game_id(self) -> str:
        return self.resource_id

    def is_available(self) -> bool:
        return self.available_copies > 0

    def suits_group(self, group_size: int) -> bool:
        return self.is_available() and (self.min_players <= group_size <= self.max_players)

    def checkout_copy(self) -> None:
        if self.available_copies < 1:
            raise ValueError(f"No copies of '{self.title}' are currently available.")
        self.available_copies -= 1

    def return_copy(self) -> None:
        if self.available_copies < self.total_copies:
            self.available_copies += 1

    def __str__(self) -> str:
        players = f"{self.min_players}-{self.max_players}"
        avail = f"{self.available_copies}/{self.total_copies}"
        return f"{self.game_id:<6} {self.title:<20} {players:<10} {avail:<12} ₹{self.hourly_rate:<9.2f}"


class CafeInventory:
    """Composes the café's tables and board game library."""

    def __init__(self, tables: list[Table], games: list[BoardGame]):
        self.tables = tables
        self.games = games

    @classmethod
    def default(cls) -> "CafeInventory":
        tables = [
            Table("T1", 2, True),
            Table("T2", 2, False),  # In use by B101
            Table("T3", 4, True),   # Freed after B103 completed
            Table("T4", 4, False),  # In use by B102
            Table("T5", 6, True),
            Table("T6", 8, True),
        ]
        games = [
            BoardGame("G1", "Chess", 2, 2, 3, 2, 80.0),       # 1 copy in use by B101
            BoardGame("G2", "Ludo", 2, 4, 4, 4, 70.0),
            BoardGame("G3", "Monopoly", 2, 6, 3, 2, 130.0),   # 1 copy in use by B102
            BoardGame("G4", "Carrom", 2, 4, 3, 3, 100.0),     # Returned after B103 completed
            BoardGame("G5", "Uno", 2, 8, 5, 5, 60.0),
        ]
        return cls(tables, games)

    def find_table(self, table_id: str) -> Table | None:
        return next((t for t in self.tables if t.matches_id(table_id)), None)

    def find_game(self, game_id: str) -> BoardGame | None:
        return next((g for g in self.games if g.matches_id(game_id)), None)

    def get_suitable_tables(self, group_size: int) -> list[Table]:
        return [t for t in self.tables if t.can_accommodate(group_size)]

    def get_suitable_games(self, group_size: int) -> list[BoardGame]:
        return [g for g in self.games if g.suits_group(group_size)]

    def view_all_tables(self) -> None:
        print("\n--- CAFÉ TABLES ---")
        print(f"{'ID':<6} {'Capacity':<10} {'Status':<12}")
        print("-" * 30)
        for table in self.tables:
            print(table)

    def view_all_games(self) -> None:
        print("\n--- BOARD GAME LIBRARY ---")
        print(f"{'ID':<6} {'Title':<20} {'Players':<10} {'Available':<12} {'Rate/Hr':<10}")
        print("-" * 62)
        for game in self.games:
            print(game)
