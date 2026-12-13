# Replication Instructions

## Tested environment

- macOS 14.2, Apple silicon (ARM64).
- Python 3.12.4; Flask 3.1.3; pytest 9.2.0. Exact Python package versions are listed in `requirements.txt`.
- A modern web browser with JavaScript and SVG support. The application is intended to run locally.

The automated tests were run on the environment above. Other operating systems have not been verified for this submission.

## Setup

1. Install [Python 3.12.4](https://www.python.org/downloads/release/python-3124/), including pip, and Git.
2. Clone the public repository and enter it, replacing the URL below if it differs from the submitted URL:

   ```sh
   git clone https://github.com/Kendaz7/BLOOM_Infosci102.git
   cd BLOOM_Infosci102
   ```

3. Create and activate a virtual environment:

   ```sh
   python3 -m venv .venv
   source .venv/bin/activate
   ```

   On Windows, use `py -3.12 -m venv .venv` and activate it with `.venv\Scripts\activate` in Command Prompt, or `.venv\Scripts\Activate.ps1` in PowerShell.

4. Install the exact dependency versions:

   ```sh
   python -m pip install -r requirements.txt
   ```

No API key, external service, dataset, model weights, or extra assets are required. Bloom generates its flowers in code. The garden and journal JSON files are created when used; a fresh copy starts empty.

## Run and verify

1. Run `python app.py` or `python3 app.py` for mac and open <http://127.0.0.1:5001>.
2. Select **Start**, answer the check-in and safety questions, and submit. For a non-crisis check-in, the app should show an emotion profile and a breathing plan with a flower. Select **Begin** to start the animation and breathing cues.
3. Select **Save this flower**, wait for the confirmation, and visit **My garden**. The flower should appear and remain after restarting the app.
4. On the session page, select **Reflect on this session**, choose an after-session rating, optionally write a note, and save. **My journal** should show the before and after ratings, note, and matching flower.
5. Run `python -m pytest` from the project folder. The test suite should pass; the program had 132 passing tests.

If the user answers 3 or above in the safety question, they will be directed to a support page instead of a breathing plan. Bloom is a practice aid, not medical or diagnostic advice. To stop the app, press Ctrl+C in the terminal.

## Local files

`garden_data.json` and `journal_data.json` are created in the project directory. The latter contains personal notes in unencrypted text. These files are excluded from Git and are not included in a clean checkout.
