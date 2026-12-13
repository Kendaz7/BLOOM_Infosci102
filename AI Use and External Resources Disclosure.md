# AI Use and External Resources Disclosure

## Claude (claude.ai, free tier, Sonnet 5.5 Medium)
- I came up with the stress guide and breathing flower idea; Claude helped me expand and develop it.
- Helped with debugging 
- Helped scope features, plan the schedule, and draft the proposal and its structure.
- Explained concepts: polar rose curves, phyllotaxis, cosine similarity.
- Claude wrote a starter version of `emotion.py` (EmotionAnalyzer,
  draft questions and weights, safety rule) and `tests/test_emotion.py`.

- Claude wrote the structure and tests for flower.py and breathing.py, and I wrote the function bodies.
- Claude wrote app.py, the HTML templates, static/style.css, and tests/test_app.py.

- Claude wrote the breathing animation (breathing_animation, the animated build_flower_svg, the Begin button and cue text script) and its tests.

## Codex (OpenAI, based on GPT-6)
- Helped implement the garden, including local JSON storage, flower rendering,
  the garden page, and tests. Revised the appearance and buttons following my feedback.
- Helped implement the reflection and journal features: before/after stress ratings,
  optional notes, local JSON storage, journal history, and tests. Added the matching
  flower beside each journal entry.
- Ran the automated test suite.

## Grammarly
- Used to check grammar and improve the proposal's wording. The model/version was not recorded.

## Other resources
- No other tutorials, documentation, or outside resources were reported.
- The project uses [Python](https://www.python.org/), [Flask](https://flask.palletsprojects.com/), and [pytest](https://docs.pytest.org/) as its language, web framework, and test framework.
