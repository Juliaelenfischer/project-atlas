
# ATLAS | Revenue Intelligence

### Hotel Revenue Management & Business Intelligence Platform

Developed by Julia Fischer


## Live Demo

[![Launch ATLAS](https://img.shields.io/badge/ATLAS-Live_Demo-24966d?style=for-the-badge)](https://atlas-revenue-intelligence.streamlit.app/)

Explore the interactive dashboard directly in your browser.
No installation required.

**Professional Portfolio:**  
[Julia Fischer | Hospitality, Data & Technology](https://julia-fischer-project-atlas.lovable.app/)


## Project Overview

ATLAS is a hotel revenue intelligence application designed
to transform hospitality data into actionable business insights.

The project combines hotel operations, revenue management,
data analytics and software development to support
data-driven decision-making in the hospitality industry.

It is based on a fictional four-star urban hotel in Lisbon,
Portugal, with 180 rooms and 15,947 synthetic reservations.

## Business Objectives

- Monitor hotel revenue performance.
- Automate revenue management calculations.
- Analyse room category performance.
- Evaluate distribution channel profitability.
- Understand market segmentation.
- Monitor budget performance and financial deviations.
- Support strategic decision-making through interactive data.

## Key Features

### Executive Overview
- Occupancy
- Average Daily Rate (ADR)
- Revenue per Available Room (RevPAR)
- Total Room Revenue
- Sold and Available Room Nights

### Revenue Performance
- Daily revenue trends
- Monthly revenue analysis
- Interactive date filters

### Room Type Analysis
- Occupancy by room category
- ADR and RevPAR by room category
- Inventory utilisation
- Revenue contribution

### Distribution Channel Profitability
- Gross revenue
- Simulated distribution commissions
- Net revenue
- Net ADR
- Channel performance comparison

### Market Segmentation
- Leisure, Corporate and Group segments
- Revenue contribution
- ADR by segment
- Reservation volume

### Budget vs. Actual
- Monthly budget targets
- Actual revenue
- Budget variance
- Budget achievement
- Downloadable CSV reports

### Reservation Management
- Interactive reservation database view
- Room categories
- Booking and stay dates
- Distribution channels
- Market segments

## Technology Stack

| Technology | Purpose |
|------------|---------|
| Python | Business logic and calculations |
| Pandas | Data processing and analytics |
| SQLite | Relational database |
| SQL | Database queries |
| Streamlit | Interactive web application |
| Git | Version control |
| TOML | Application theme configuration |

## Hotel Profile

| Attribute | Value |
|-----------|-------|
| Hotel | The Atlas Hotel |
| Location | Lisbon, Portugal |
| Category | 4-star urban hotel |
| Total Rooms | 180 |
| Standard Rooms | 100 |
| Superior Rooms | 50 |
| Deluxe Rooms | 20 |
| Suites | 10 |
| Analysis Period | January - November 2026 |

## Simulated Performance

| KPI | Result |
|-----|--------|
| Reservations | 15,947 |
| Available Room Nights | 60,120 |
| Sold Room Nights | 47,940 |
| Occupancy | 79.74% |
| ADR | EUR 146.67 |
| RevPAR | EUR 116.96 |
| Room Revenue | EUR 7,031,430.14 |
| Revenue Budget | EUR 6,975,945.00 |
| Budget Achievement | 100.80% |

## Data Architecture

The application uses a relational SQLite database.

The room_types table stores room categories, inventory
and base rates.

The reservations table stores booking information,
stay dates, rates, distribution channels and segments.

Python and Pandas transform reservations into individual
room nights to calculate accurate date-based revenue KPIs.

Streamlit provides the interactive presentation layer.

## Project Structure

    project-atlas/
    |
    |-- .streamlit/
    |   |-- config.toml
    |
    |-- app.py
    |-- init_db.py
    |-- generate_data.py
    |-- kpis.py
    |-- requirements.txt
    |-- .gitignore
    |-- README.md

## Installation

Clone this repository and open the project directory.

Create a virtual environment:

    python -m venv .venv

Activate the environment on Windows:

    .\.venv\Scripts\Activate.ps1

Install dependencies:

    python -m pip install -r requirements.txt

Initialise the database:

    python init_db.py

Generate synthetic reservations:

    python generate_data.py

Calculate revenue KPIs:

    python kpis.py

Launch the application:

    python -m streamlit run app.py

Open the following address in your browser:

    http://localhost:8501

## Testing and Validation

The project has undergone manual functional testing,
including:

- Database creation and connectivity
- Revenue KPI calculations
- Date filtering
- Responsive KPI cards
- Distribution commission calculations
- Budget variance calculations
- CSV report generation
- Excel compatibility
- Database reproducibility

A clean database reconstruction reproduced the original
15,947 reservations and revenue KPI results using the
same Python environment.

## Current Limitations

ATLAS is a functional portfolio prototype, not a
production-ready hotel management system.

All hotel information, reservations, rates, commissions
and budget targets are synthetic.

The current version uses simplified seasonality,
constant nightly rates within each reservation and
completed reservations only.

It does not currently connect to a live PMS or
implement predictive forecasting.

## Future Development

- Booking pace and pickup analysis
- Demand forecasting
- Dynamic pricing recommendations
- Competitive benchmarking
- Advanced profitability analysis
- PMS and API integrations
- Operational demand forecasting
- Workforce optimisation
- Automated task allocation
- Guest intelligence and loyalty analytics

## About the Developer

Julia Fischer

Hotel Operations Manager with a Bachelor's degree
in Hospitality Management, an MBA and a Master's
in Revenue Management and Hospitality.

Professional interests include hospitality technology,
revenue management, business intelligence,
product management and operational automation.

ATLAS was developed as a hands-on portfolio project
combining hospitality domain expertise with
AI-assisted software development and data analytics.

## Disclaimer

The Atlas Hotel is entirely fictional.

No confidential hotel information, real guest records
or proprietary business data have been used.

This project is intended for educational,
demonstration and professional portfolio purposes.

## Project Status

Version 0.2 - Functional MVP
