"""emotion.py - turns check-in answers into an emotion profile.

An "emotion profile" is a dictionary like:
    {"anxious": 0.41, "overwhelmed": 0.20, "angry": 0.05, "low": 0.04, "restless": 0.30}
The numbers add up to 1, so each one reads as "share of the user's stress
that looks like this emotion".
"""

# The emotions Bloom can recognize. 
CATEGORIES = ["anxious", "overwhelmed", "angry", "low", "restless"]

# Answers use a 1-5 scale: 1 = "not at all", 5 = "very much".
MIN_ANSWER = 1
MAX_ANSWER = 5


QUESTIONS = [
    {"text": "My thoughts are racing or hard to slow down.",
     "weights": {"anxious": 0.6, "restless": 0.6}},
    {"text": "I keep worrying about things that might go wrong.",
     "weights": {"anxious": 1.0}},
    {"text": "I have too much to do and don't know where to start.",
     "weights": {"overwhelmed": 1.0, "anxious": 0.3}},
    {"text": "I feel like I might shut down because everything is too much.",
     "weights": {"overwhelmed": 0.8, "low": 0.3}},
    {"text": "Small things are irritating me more than usual.",
     "weights": {"angry": 1.0}},
    {"text": "My body feels tense (jaw, shoulders, chest).",
     "weights": {"anxious": 0.4, "angry": 0.4, "restless": 0.3}},
    {"text": "I feel low on energy or motivation.",
     "weights": {"low": 1.0}},
    {"text": "It's hard for me to sit still or relax.",
     "weights": {"restless": 1.0, "anxious": 0.2}},
]

# The safety question is NOT part of the emotion scoring. It has its own rule:
# if the answer is at or above the threshold, the app should skip the normal
# flow and show crisis resources instead. (Yours to change: wording and threshold.)
SAFETY_QUESTION = "I feel hopeless or unsafe."
SAFETY_THRESHOLD = 3


class EmotionAnalyzer:
    """Scores check-in answers and produces an emotion profile.

    Single responsibility: turn answers into numbers. It does not decide what
    the user should do (that is the BreathingPlanner's job later).
    """

    def __init__(self, questions=QUESTIONS, categories=CATEGORIES):
        # Defensive check: every weight must point to a known category,
        # so a typo like "anxous" fails loudly instead of being silently ignored.
        for question in questions:
            for category in question["weights"]:
                if category not in categories:
                    raise ValueError(f"Unknown category in weights: {category!r}")
        self.questions = questions
        self.categories = categories

    def _check_answer(self, answer):
        """Raise ValueError unless answer is a whole number from 1 to 5."""
        # bool is a subtype of int in Python (True == 1), so exclude it explicitly.
        if isinstance(answer, bool) or not isinstance(answer, int):
            raise ValueError(f"Answer must be a whole number, got {answer!r}")
        if not MIN_ANSWER <= answer <= MAX_ANSWER:
            raise ValueError(
                f"Answer must be between {MIN_ANSWER} and {MAX_ANSWER}, got {answer}"
            )

    def analyze(self, answers):
        """Turn a list of 1-5 answers (one per question) into an emotion profile."""
        if len(answers) != len(self.questions):
            raise ValueError(
                f"Expected {len(self.questions)} answers, got {len(answers)}"
            )
        for answer in answers:
            self._check_answer(answer)

        # Step 1: add up evidence for each category.
        # We use (answer - 1) so that "not at all" (1) adds nothing,
        # and "very much" (5) adds the most (4).
        totals = {category: 0.0 for category in self.categories}
        for answer, question in zip(answers, self.questions):
            intensity = answer - MIN_ANSWER
            for category, weight in question["weights"].items():
                totals[category] += intensity * weight

        # Step 2: normalize so the profile adds up to 1.
        grand_total = sum(totals.values())
        if grand_total == 0:
            # The user answered "not at all" to everything: no stress signal,
            # and we can't divide by zero. Return an all-zero profile and let
            # the caller treat it as "nothing to work on".
            return {category: 0.0 for category in self.categories}
        return {category: total / grand_total for category, total in totals.items()}

    def is_safety_concern(self, safety_answer):
        """Return True if the safety answer means the app should show crisis resources."""
        self._check_answer(safety_answer)
        return safety_answer >= SAFETY_THRESHOLD


if __name__ == "__main__":
    # Quick demo: run `python emotion.py` to see a sample profile.
    analyzer = EmotionAnalyzer()
    for q in QUESTIONS:
        print(q["text"])
        print(" ")
    sample_answers = [int(x) for x in input('1-5: how much do you agree with the statements? ').split(',')]  # a fairly anxious day
    profile = analyzer.analyze(sample_answers)
    print("Sample answers:", sample_answers)
    print("Emotion profile:")
    for emotion, score in sorted(profile.items(), key=lambda item: item[1], reverse=True):
        print(f"  {emotion:<12} {score:.2f}")
    print("Sum of profile:", round(sum(profile.values()), 2))
