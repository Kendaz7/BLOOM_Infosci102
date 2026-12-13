# Bloom: A Stress Guide

**Kinda Zoabi · INFO SCI 102**

Bloom is a Flask web app that helps users check in with their feelings and suggests a breathing practice. It scores the check-in, selects a breathing technique, and presents a flower that animates with the breath. Users can save a flower to a garden and reflect on their stress before and after a session. Bloom is a practice aid, not medical or diagnostic advice.

## Input and output

- **Inputs:** answers to eight check-in questions and a safety question (a scale of 1-5), a stress rating from 1 to 10, and an optional post-session stress rating and journal note.
- **Outputs:** an emotion profile, a breathing plan and animated SVG flower, a locally saved garden, and a locally saved journal.

## Example inputs and expected outputs

Enter the eight check-in answers in the order they appear in the app. Each answer is on a 1–5 scale; stress is on a 1–10 scale. The safety answer is for the separate safety question.

| Eight check-in answers | Stress | Safety answer | Expected output |
| --- | ---: | ---: | --- |
| `4, 5, 2, 1, 1, 3, 1, 2` | 7 | 1 | 4-7-8 breathing and its flower |
| `2, 1, 5, 5, 2, 2, 2, 2` | 8 | 2 | Box breathing and its flower |
| `2, 1, 1, 1, 5, 4, 2, 1` | 6 | 1 | Extended exhale and its flower |
| `1, 1, 2, 3, 1, 1, 5, 1` | 4 | 2 | Even breathing and its flower |
| `3, 1, 1, 1, 1, 2, 1, 5` | 5 | 1 | Coherent breathing and its flower |
| `4, 5, 2, 1, 1, 3, 1, 2` | 7 | 3 | Safety page instead of a breathing plan |

The safety page also appears for safety answers of 4 or 5. These examples are test inputs, not recommendations for answering the safety question.

See [Replication Instructions](REPLICATION.md) for setup, commands, and a walkthrough. See [AI Use and External Resources Disclosure](AI%20Use%20and%20External%20Resources%20Disclosure.md) for tool-use details.
