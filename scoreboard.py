from collections import Counter


class ScoreBoard:
    # Poängkonstanter
    BONUS_THRESHOLD = 63
    BONUS_SCORE = 35
    FULL_HOUSE_SCORE = 25
    SMALL_STRAIGHT_SCORE = 30
    LARGE_STRAIGHT_SCORE = 40
    YAHTZEE_SCORE = 50

    def __init__(self):
        self.scores = {
            # Övre sektion
            "ones": None,
            "twos": None,
            "threes": None,
            "fours": None,
            "fives": None,
            "sixes": None,
            # Nedre sektion
            "three_kind": None,
            "four_kind": None,
            "full_house": None,
            "small_straight": None,
            "large_straight": None,
            "yahtzee": None,
            "chance": None,
        }
        self.bonus = 0

    def upper_total(self):
        """Summerar övre sektionen (ones-sixes)"""
        upper_cats = ["ones", "twos", "threes", "fours", "fives", "sixes"]
        return sum(self._safe_score(cat) for cat in upper_cats)

    def _safe_score(self, category):
        """Konverterar None till 0 för säker summering"""
        return self.scores.get(category, 0) or 0

    def update_bonus(self):
        """Ger 35 poäng bonus om övre sektionen >= 63"""
        if self.upper_total() >= self.BONUS_THRESHOLD:
            self.bonus = self.BONUS_SCORE

    def calculate(self, category, values):
        """Beräknar poäng för given kategori och tärningar"""
        if self.scores[category] is not None:
            return 0  # Kategorin är redan använd

        counts = Counter(values)
        score = 0

        # ÖVRE SEKTION (summa av siffror)
        if category == "ones":
            score = values.count(1) * 1
        elif category == "twos":
            score = values.count(2) * 2
        elif category == "threes":
            score = values.count(3) * 3
        elif category == "fours":
            score = values.count(4) * 4
        elif category == "fives":
            score = values.count(5) * 5
        elif category == "sixes":
            score = values.count(6) * 6

        # NEDRE SEKTION
        elif category == "three_kind":
            score = sum(values) if max(counts.values()) >= 3 else 0
        elif category == "four_kind":
            score = sum(values) if max(counts.values()) >= 4 else 0
        elif category == "full_house":
            score = self.FULL_HOUSE_SCORE if sorted(counts.values()) == [2, 3] else 0
        elif category == "small_straight":
            unique = sorted(set(values))
            score = self.SMALL_STRAIGHT_SCORE if self._has_straight(unique, 4) else 0
        elif category == "large_straight":
            unique = sorted(set(values))
            score = self.LARGE_STRAIGHT_SCORE if self._has_straight(unique, 5) else 0
        elif category == "yahtzee":
            score = self.YAHTZEE_SCORE if max(counts.values()) == 5 else 0
        elif category == "chance":
            score = sum(values)

        self.scores[category] = score  # type: ignore # type : ignore

    def _has_straight(self, unique, length):
        """Kollar om unique innehåller en sekvens av 'length' raka tal"""
        for i in range(len(unique) - length + 1):
            if unique[i + length - 1] - unique[i] == length - 1:
                return True
        return False

    def total(self):
        """Totalpoäng = övre + bonus + nedre"""
        upper = self.upper_total()
        lower_cats = [
            cat
            for cat in self.scores
            if cat not in ["ones", "twos", "threes", "fours", "fives", "sixes"]
        ]
        lower = sum(self._safe_score(cat) for cat in lower_cats)
        return upper + self.bonus + lower

    def to_dict(self):
        """För serialisering till JSON"""
        return {"scores": self.scores, "bonus": self.bonus, "total": self.total()}

    @classmethod
    def from_dict(cls, data):
        """Skapar ScoreBoard från dictionary"""
        sb = cls()
        sb.scores = data.get("scores", sb.scores)
        sb.bonus = data.get("bonus", 0)
        return sb
