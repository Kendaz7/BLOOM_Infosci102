# Bloom: a Stress Guide Tool

Bloom matches a breathing session to how the user feels and shows it as an
animated flower. Built for INFO SCI 102 (design stream).

## How to run
- Install: `pip install pytest flask`
- Run the app: `python app.py`, then open http://127.0.0.1:5000 in a browser
- Demo of the emotion analyzer: `python emotion.py`
- Tests: `pytest`

## Files
- `app.py`: Flask routes only (check-in form, result page, crisis page)
- `emotion.py`: EmotionAnalyzer (check-in answers -> emotion profile)
- `breathing.py`: BreathingPattern and BreathingPlanner (profile -> breathing plan)
- `flower.py`: generates the flower as SVG text (rose curve petals)
- `templates/`, `static/`: HTML pages and CSS
- `tests/`: pytest tests

## AI use and sources
See `ai_log.md`.

## Not medical advice
Bloom is a practice aid, not a medical or diagnostic tool.
