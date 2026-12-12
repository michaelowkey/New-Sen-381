# Group 12 – Nigerian Solar Potential Monitor

SEN 381 project dashboard examining NASA POWER solar radiation and temperature data for ten selected Nigerian cities from 2015–2025.

## Run locally
1. Install Python 3.10 or newer.
2. Open a terminal in this folder.
3. Run `pip install -r requirements.txt`.
4. Run `python app.py`.
5. Open `http://127.0.0.1:8050`.

## Deploy
Push this folder to a public GitHub repository, then create a Render Web Service using:
- Build command: `pip install -r requirements.txt`
- Start command: `gunicorn app:server`
- Runtime: Python

## Notes
Rainy/dry season categories and Harmattan months follow the simplified month-based definitions in the Group 12 EDA notebook. The dataset does not contain direct rainfall or dust measurements.
