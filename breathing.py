"""breathing.py - breathing patterns, and the planner that picks one for the user.

Big picture:
    emotion profile  --BreathingPlanner-->  best technique  -->  a "plan"
                                                                 (technique, pattern, number of breaths)

The plan is what the web app shows, and its timings later drive the flower animation.

"""
from emotion import CATEGORIES

# ---------------------------------------------------------------------------
# Default technique and limits for stress ratings and breath counts.
# ---------------------------------------------------------------------------
DEFAULT_TECHNIQUE = "coherent"   # used when the profile has no stress signal at all
MIN_STRESS, MAX_STRESS = 1, 10   # the before-session stress rating scale
MIN_BREATHS, MAX_BREATHS = 5, 10

# ---------------------------------------------------------------------------
# The technique table.
#   "timings": (inhale, hold_in, exhale, hold_out) in seconds
#   "suits":   how well the technique fits each emotion, 0 (not at all) to 1 (very well)
# The suitability weights are design choices, not clinical measurements.
# ---------------------------------------------------------------------------
TECHNIQUES = {
    "box": {
        "label": "Box breathing",
        "timings": (4, 4, 4, 4),
        "suits": {"anxious": 0.3, "overwhelmed": 0.9, "angry": 0.2, "low": 0.0, "restless": 0.6},
    },
    "four_seven_eight": {
        "label": "4-7-8 breathing",
        "timings": (4, 7, 8, 0),
        "suits": {"anxious": 1.0, "overwhelmed": 0.3, "angry": 0.2, "low": 0.1, "restless": 0.4},
    },
    "extended_exhale": {
        "label": "Extended exhale",
        "timings": (4, 0, 6, 0),
        "suits": {"anxious": 0.6, "overwhelmed": 0.2, "angry": 1.0, "low": 0.0, "restless": 0.2},
    },
    "coherent": {
        "label": "Coherent breathing",
        "timings": (5, 0, 5, 0),
        "suits": {"anxious": 0.4, "overwhelmed": 0.3, "angry": 0.3, "low": 0.2, "restless": 0.8},
    },
    "even": {
        "label": "Even breathing",
        "timings": (3, 0, 3, 0),
        "suits": {"anxious": 0.2, "overwhelmed": 0.3, "angry": 0.2, "low": 1.0, "restless": 0.3},
    },
}


def get_technique(name):
    """Return the table entry for a technique name, or raise ValueError."""
    if name not in TECHNIQUES:
        raise ValueError(f"Unknown technique: {name!r}. Choose from {list(TECHNIQUES)}")
    return TECHNIQUES[name]


class BreathingPattern:
    """Hold the length of each part of one breath, in seconds."""

    def __init__(self, inhale, hold_in, exhale, hold_out):
        """Check the timings before saving them in the pattern."""
        values = [inhale, hold_in, exhale, hold_out]

        for value in values:
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise ValueError(f"timings must be numbers, got {value}")

        if inhale <= 0 or exhale <= 0:
            raise ValueError("inhale and exhale must be greater than 0")

        if hold_in < 0 or hold_out < 0:
            raise ValueError("holds can't be negative")

        self.inhale = inhale
        self.hold_in = hold_in
        self.exhale = exhale
        self.hold_out = hold_out

    @property
    def cycle_seconds(self):
        """Return the total time for one full breath."""
        return self.inhale + self.hold_in + self.exhale + self.hold_out

# ---------------------------------------------------------------------------
# BreathingPlanner turns an emotion profile into a plan.
# ---------------------------------------------------------------------------
class BreathingPlanner:
    """Picks a breathing technique for an emotion profile.

    Single responsibility: decide WHAT to practice (not how it is drawn or shown).
    """

    def __init__(self, techniques=TECHNIQUES, categories=CATEGORIES):
        """Store the technique table and the list of emotion categories.
        """
        for name, entry in techniques.items():
            for category in entry["suits"]:
                if category not in categories:
                    raise ValueError(f"Technique {name} has unknown category {category}")

        self.techniques = techniques
        self.categories = categories

    def score(self, profile, technique):
        """How well a technique fits a profile: multiply matching numbers and add them up.
        Example: profile {"anxious": 0.7, "restless": 0.3, others 0} and a technique
        with suits {"anxious": 1.0, "restless": 0.4, ...} scores 0.7*1.0 + 0.3*0.4 = 0.82.

        """
        if technique not in self.techniques:
            raise ValueError(f"Unknown technique: {technique!r}")
        for category in self.categories:
            if category not in profile:
                raise ValueError(f"profile is missing {category!r}")

        suits = self.techniques[technique]["suits"]
        total = 0
        for category in self.categories:
            total += profile[category] * suits[category]
        return total

    def rank(self, profile):
        """Return a list of (technique_name, score) pairs, best first."""
        best_tech = []
        for t in self.techniques:
            best_tech.append((t,self.score( profile, t)))
        best_tech = sorted(best_tech, key=lambda pair:pair[1], reverse=True)
        return best_tech


    def choose(self, profile):
        """Return the NAME of the best technique for the profile.

        Design decision: if every score is 0 (the profile is all zeros, meaning the
        user answered "not at all" to everything), there is nothing to match, so
        return DEFAULT_TECHNIQUE instead of an arbitrary first item.
        """
        scores = [p[1] for p in self.rank(profile)]
        if all(score ==0 for score in scores):
            return DEFAULT_TECHNIQUE
        return self.rank(profile)[0][0]

    def breath_count(self, stress_level):
        """Choose a breath count between the minimum and maximum for a 1–10 rating."""
        if (isinstance(stress_level, bool) or not isinstance(stress_level, int)
                or not MIN_STRESS <= stress_level <= MAX_STRESS):
            raise ValueError(
                f"stress_level must be a whole number from {MIN_STRESS} to {MAX_STRESS}, got {stress_level!r}"
            )
        # Higher stress ratings add more breaths, up to MAX_BREATHS.
        extra = (stress_level - MIN_STRESS) * (MAX_BREATHS - MIN_BREATHS) // (MAX_STRESS - MIN_STRESS)
        return MIN_BREATHS + extra

    def make_plan(self, profile, stress_level):
        """Combine everything into one plan dictionary for the web app.

        Return a dictionary with these keys:
            "technique": the technique name (e.g. "box")
            "label":     the readable name (e.g. "Box breathing")
            "pattern":   a BreathingPattern built from the technique's timings
            "breaths":   the number of breaths
            """
        tech = self.choose(profile)
        plan_dic = {
            "technique": tech,
            "label": self.techniques[tech]["label"],
            "pattern": BreathingPattern(*self.techniques[tech]["timings"]),
            "breaths": self.breath_count(stress_level),
        }
        return plan_dic

if __name__ == "__main__":
    # Run `python breathing.py` to see an example plan.
    from emotion import EmotionAnalyzer

    analyzer = EmotionAnalyzer()
    profile = analyzer.analyze([4, 5, 3, 2, 1, 4, 2, 4])   # a fairly anxious day
    plan = BreathingPlanner().make_plan(profile, stress_level=7)
    print("Technique:", plan["label"])
    print("Cycle seconds:", plan["pattern"].cycle_seconds)
    print("Breaths:", plan["breaths"])
