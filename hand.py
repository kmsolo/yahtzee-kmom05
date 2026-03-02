# hand.py - KMOM03 VERSION MED SESSION
import random


class Dice:
    def __init__(self):
        self.value = 0

    def roll(self):
        self.value = random.randint(1, 6)
        return self.value


class Hand:
    def __init__(self):
        self.dice = [Dice() for _ in range(5)]
        self.held = [False] * 5
        self.throws_left = 3

    def roll(self):
        if self.throws_left > 0:
            for i, die in enumerate(self.dice):
                if not self.held[i]:
                    die.roll()
            self.throws_left -= 1

    def toggle_hold(self, index):
        if 0 <= index < 5:
            self.held[index] = not self.held[index]

    def get_values(self):
        return [die.value for die in self.dice]

    def reset_round(self):
        self.throws_left = 3
        self.held = [False] * 5

    # ★ NYA SESSION-METODER ★
    def to_dict(self):
        """För Flask session - JSON-kompatibel."""
        return {
            "dice": self.get_values(),
            "held": self.held,
            "throws_left": self.throws_left,
        }

    @classmethod
    def from_dict(cls, data):
        """Ladda från session data."""
        hand = cls()
        # Återställ dice-värden
        for i, val in enumerate(data["dice"]):
            hand.dice[i].value = val
        hand.held = data["held"]
        hand.throws_left = data["throws_left"]
        return hand

    def __repr__(self):
        values = self.get_values()
        holds = ["H" if h else "." for h in self.held]
        return f"[{values}] {holds} ({self.throws_left} kast kvar)"
