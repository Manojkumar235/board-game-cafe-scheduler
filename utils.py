import re


class InputValidator:
    """Encapsulates safe CLI input parsing, validation, and confirmations."""

    @staticmethod
    def get_valid_int(prompt: str, min_val: int = 1, max_val: int = 100) -> int:
        while True:
            raw = input(prompt).strip()
            if raw.isdigit():
                val = int(raw)
                if min_val <= val <= max_val:
                    return val
            print(f"Invalid input. Enter a whole number between {min_val} and {max_val}.")

    @staticmethod
    def get_valid_float(prompt: str, min_val: float = 0.5, max_val: float = 12.0) -> float:
        while True:
            raw = input(prompt).strip()
            try:
                val = float(raw)
                if min_val <= val <= max_val:
                    return val
            except ValueError:
                pass
            print(f"Invalid input. Enter a number between {min_val} and {max_val}.")

    @classmethod
    def get_valid_duration(cls, prompt: str, min_hrs: float = 0.5, max_hrs: float = 12.0) -> float:
        """Enforces clean 0.5-hour increments."""
        while True:
            val = round(cls.get_valid_float(prompt, min_hrs, max_hrs), 2)
            if (val * 2) % 1 == 0:
                return val
            print("Duration must be in 0.5-hour increments (e.g., 1.0, 1.5, 2.0).")

    @staticmethod
    def get_non_empty_string(prompt: str) -> str:
        while True:
            val = input(prompt).strip()
            if val:
                return val
            print("Input cannot be empty. Please try again.")

    @staticmethod
    def is_valid_customer_name(name: str) -> bool:
        cleaned = name.strip()
        if not (2 <= len(cleaned) <= 60):
            return False
        return bool(re.match(r"^(?=.*[A-Za-z])[A-Za-z\s\-'.]+$", cleaned))

    @classmethod
    def get_valid_customer_name(cls, prompt: str) -> str:
        while True:
            raw = cls.get_non_empty_string(prompt).strip()
            if cls.is_valid_customer_name(raw):
                return re.sub(r"\s+", " ", raw)
            print("Invalid name. Use 2-60 letters (spaces, hyphens, and apostrophes allowed).")

    @classmethod
    def confirm_action(cls, prompt: str) -> bool:
        while True:
            ans = cls.get_non_empty_string(f"{prompt} (y/n): ").strip().lower()
            if ans in ("y", "yes"):
                return True
            if ans in ("n", "no"):
                return False
            print("Please enter 'y' or 'n'.")