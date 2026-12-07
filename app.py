"""app.py - Flask routes only. The real logic lives in emotion.py, breathing.py, flower.py.

Flow:
    GET  /        -> show the check-in form
    POST /result  -> read the answers, then either
                       - show the crisis page (if the safety answer is high), or
                       - build an emotion profile -> breathing plan -> flower, and show them
"""
from flask import Flask, render_template, request

from emotion import EmotionAnalyzer, QUESTIONS, SAFETY_QUESTION
from breathing import BreathingPlanner, MIN_STRESS, MAX_STRESS
from flower import build_flower_svg

app = Flask(__name__)

# One analyzer and one planner are enough for the whole app: they hold no
# per-user data, they just do calculations.
analyzer = EmotionAnalyzer()
planner = BreathingPlanner()


def read_whole_number(form, name):
    """Read one form field as a whole number, or raise ValueError with a friendly message."""
    raw = form.get(name)
    if raw is None or raw.strip() == "":
        raise ValueError("Please answer every question.")
    try:
        return int(raw)
    except ValueError:
        raise ValueError("Answers must be whole numbers.") from None


def show_form(error=None):
    """Render the check-in form (used for the first visit and for error messages)."""
    return render_template(
        "index.html",
        questions=QUESTIONS,
        safety_question=SAFETY_QUESTION,
        min_stress=MIN_STRESS,
        max_stress=MAX_STRESS,
        error=error,
    )


@app.route("/")
def index():
    return show_form()


@app.route("/result", methods=["POST"])
def result():
    try:
        # The safety answer is checked FIRST, before anything else is read, so a
        # problem with the other fields can never get in the way of showing help.
        safety_answer = read_whole_number(request.form, "safety")
        if analyzer.is_safety_concern(safety_answer):
            return render_template("crisis.html")

        answers = [read_whole_number(request.form, f"q{i}") for i in range(len(QUESTIONS))]
        stress_level = read_whole_number(request.form, "stress")

        profile = analyzer.analyze(answers)               # emotion.py
        plan = planner.make_plan(profile, stress_level)   # breathing.py
    except ValueError as error:
        # The logic modules raise ValueError for bad input; show it and let the user retry.
        return show_form(error=str(error)), 400

    # Highest emotion first, as whole percentages, for the bar chart on the page.
    ranked = sorted(profile.items(), key=lambda item: item[1], reverse=True)
    profile_rows = [(name, round(score * 100)) for name, score in ranked]
    top_names = [name for name, percent in profile_rows[:2] if percent > 0]

    return render_template(
        "result.html",
        plan=plan,
        profile_rows=profile_rows,
        top_names=top_names,
        no_signal=sum(profile.values()) == 0,
        flower_svg=build_flower_svg(plan["technique"]),   # flower.py
    )


if __name__ == "__main__":
    app.run(debug=True)
