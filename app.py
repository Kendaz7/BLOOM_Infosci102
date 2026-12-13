"""Connect Bloom's web pages to the emotion, breathing, flower, garden, and journal modules.

The main flow is home -> check-in -> breathing session -> reflection or garden.
The safety answer can direct the user to a support page instead of a session.
"""
from pathlib import Path
from uuid import uuid4

from flask import Flask, jsonify, redirect, render_template, request, url_for

from emotion import EmotionAnalyzer, QUESTIONS, SAFETY_QUESTION
from breathing import BreathingPlanner, MIN_STRESS, MAX_STRESS
from flower import build_flower_svg
from garden import GardenStore
from journal import JournalEntry, JournalStore, MAX_JOURNAL_LENGTH

app = Flask(__name__)
app.config["GARDEN_FILE"] = Path(app.root_path) / "garden_data.json"
app.config["JOURNAL_FILE"] = Path(app.root_path) / "journal_data.json"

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
        "form.html",
        questions=QUESTIONS,
        safety_question=SAFETY_QUESTION,
        min_stress=MIN_STRESS,
        max_stress=MAX_STRESS,
        error=error,
    )

@app.route("/")
def index():
    """Show the welcome page."""
    return render_template(
            "index.html"
        )
    

@app.route("/form", methods=["GET"])
def form():
    """Show the check-in questions."""
    return show_form()


@app.route("/result", methods=["POST"])
def result():
    """Check the answers and display either support resources or a breathing plan."""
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

    pattern = plan["pattern"]
    timings = [pattern.inhale, pattern.hold_in, pattern.exhale, pattern.hold_out]

    return render_template(
        "result.html",
        plan=plan,
        timings=timings,
        profile_rows=profile_rows,
        top_names=top_names,
        no_signal=sum(profile.values()) == 0,
        flower_svg=build_flower_svg(plan["technique"], timings=timings, breaths=plan["breaths"]),   # flower.py
        garden_session_id=str(uuid4()),
        stress_level=stress_level,
    )


@app.route("/reflection", methods=["POST"])
def reflection():
    """Show the reflection form with the stress rating from the check-in."""
    try:
        before = read_whole_number(request.form, "before")
        # Validate the session and original rating before displaying the form.
        entry = JournalEntry(request.form.get("session_id", ""),
                             request.form.get("technique", ""), before, before)
    except ValueError:
        return show_form(error="Please start a new check-in before reflecting."), 400
    return render_template("reflection.html", entry=entry, after="", note="",
                           error=None, min_stress=MIN_STRESS, max_stress=MAX_STRESS,
                           max_note=MAX_JOURNAL_LENGTH)


@app.route("/reflection/save", methods=["POST"])
def save_reflection():
    """Validate and save the reflection, then open the journal."""
    form = request.form
    try:
        before = read_whole_number(form, "before")
        after = read_whole_number(form, "after")
        entry = JournalEntry(form.get("session_id", ""), form.get("technique", ""),
                             before, after, form.get("note", ""))
    except ValueError as error:
        # Keep the user's text and selections visible so they can correct the form.
        return render_template("reflection.html", entry=form, after=form.get("after", ""),
                               note=form.get("note", ""), error=str(error),
                               min_stress=MIN_STRESS, max_stress=MAX_STRESS,
                               max_note=MAX_JOURNAL_LENGTH), 400
    try:
        JournalStore(app.config["JOURNAL_FILE"]).save(entry)
    except (OSError, ValueError, KeyError, TypeError):
        return render_template("reflection.html", entry=entry, after=str(after), note=entry.note,
                               error="Your reflection could not be saved. Please try again.",
                               min_stress=MIN_STRESS, max_stress=MAX_STRESS,
                               max_note=MAX_JOURNAL_LENGTH), 500
    return redirect(url_for("journal", saved=1))


@app.route("/journal")
def journal():
    """Show saved reflections, newest first."""
    try:
        entries = JournalStore(app.config["JOURNAL_FILE"]).history()
    except (OSError, ValueError, KeyError, TypeError):
        return render_template("journal.html", entries=[], error="Your journal could not be loaded. Please check the journal data file.", saved=False), 500
    return render_template("journal.html", entries=entries, error=None, saved=request.args.get("saved") == "1")


@app.route("/garden")
def garden():
    """Show flowers saved from breathing sessions."""
    try:
        flowers = GardenStore(app.config["GARDEN_FILE"]).flowers()
    except (OSError, ValueError, KeyError, TypeError):
        return render_template("garden.html", flowers=[], error="Your garden could not be loaded. Please check the garden data file."), 500
    return render_template("garden.html", flowers=flowers, error=None)


@app.route("/garden/plant", methods=["POST"])
def plant_flower():
    """Save a session's flower and return a response to the session page."""
    try:
        GardenStore(app.config["GARDEN_FILE"]).add(
            request.form.get("session_id", ""), request.form.get("technique", "")
        )
    except (ValueError, TypeError, AttributeError):
        return jsonify(error="Could not save this flower."), 400
    except (OSError, KeyError):
        return jsonify(error="Could not save your garden. Please try again."), 500
    return jsonify(saved=True)


if __name__ == "__main__":
    app.run(debug=True, port=5001)
