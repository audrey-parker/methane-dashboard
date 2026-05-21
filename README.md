# Methane Emissions Dashboard

This project contains a standalone Dash app for exploring methane production, ventilation-driven methane concentrations in dairy barns, and feasibility metrics for thermal catalytic methane oxidation.

The main app file is [methane_dashboard_app.py](/Users/audre/Documents/New%20project/methane_dashboard_app.py). Styling overrides live in [assets/tabs.css](/Users/audre/Documents/New%20project/assets/tabs.css). Python dependencies are listed in [requirements.txt](/Users/audre/Documents/New%20project/requirements.txt).

## Features

- Estimate methane production from dry matter intake (DMI)
- Explore barn volume, cow density, and ventilation effects
- Estimate methane concentration in barn airflow
- Evaluate breakeven reactor temperature
- Estimate cost per net CO2e removed

## Project Files

- `methane_dashboard_app.py`: main Dash application
- `requirements.txt`: Python dependencies
- `assets/tabs.css`: custom CSS for tab styling

## Run Locally

Create a virtual environment, install dependencies, and start the app:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python methane_dashboard_app.py
```

Then open:

```text
http://127.0.0.1:8051
```

## Push To GitHub

Initialize a repo if needed:

```bash
git init
git add methane_dashboard_app.py requirements.txt assets/tabs.css README.md
git commit -m "Add methane emissions dashboard"
```

Then connect your GitHub repo and push:

```bash
git remote add origin <your-github-repo-url>
git branch -M main
git push -u origin main
```

## Deploy As A Website

This app can be deployed directly as a Dash application on platforms like Render, Railway, or similar Python hosting services.

Typical deployment flow:

1. Push this project to GitHub.
2. Create a new web service on your hosting platform.
3. Set the build command to:

```bash
pip install -r requirements.txt
```

4. Set the start command to your platform's preferred Python app runner.

If you want, this project can also be prepared for production deployment with `gunicorn` and a `Procfile`.

## Notes

- The app currently runs on port `8051` in local development.
- If you want to embed this into an existing website, the Dash app can either be deployed as its own page or rewritten into a frontend framework such as React.
