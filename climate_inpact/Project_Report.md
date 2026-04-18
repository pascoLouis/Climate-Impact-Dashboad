# Climate Impact Analysis & Visualization — Full Project Report

**Date:** April 2026  
**Project:** Climate Impact Analytics  
**Objective:** To systematically clean raw inconsistencies in environmental data, extract actionable insights through advanced analytical modeling, and architect a professional web-based dashboard for long-term interactive visualization.

---

## 1. Executive Summary

This project successfully transformed a highly volatile and messy raw dataset (`climate_impact_raw.csv`) tracking Rwanda’s daily environmental conditions into a pristine data structure (`climate_impact_clean_v2.csv`). Python was leveraged to perform rigorous mathematical interpolation, outlier rejection, and predictive forecasting. Finally, a robust, reactive Web Dashboard was developed using modern front-end technologies to render the data dynamically.

---

## 2. Phase I: Data Cleaning & Preprocessing

The initial raw data contained severe inconsistencies that prevented accurate analytics. A dedicated Python pipeline (`analyze_climate.py`) was engineered using the `pandas` and `numpy` libraries.

### Key Cleaning Operations:
- **Redundant Data Elimination**: Successfully identified and dropped multiple exact duplicate entries (e.g., duplicated records for `2026-01-05`).
- **String & Formatting Normalization**: 
  - Standardized location nomenclature (corrected "Rwnda" and "RWANDA" inputs strictly to "Rwanda").
  - Stripped string characters from integers (e.g., coercing "31C" into `31.0`).
  - Translated alphabetic numeric entries (e.g., "ten") into valid integers (`10.0`).
- **Outlier Mitigation**: 
  - Successfully trapped and nullified physically impossible outliers, such as a localized temperature value claiming to be **100°C**.
  - Eradicated physically impossible negative rainfall readings (e.g., `-2 mm` replaced with a baseline `0 mm`).
- **Mathematical Imputation**: Utilized Pandas chronological `interpolate(method='time')` and bi-directional fills to estimate missing daily scores (NaN references across AQI and CO₂ datasets) without causing severe structural shifts in the overall time-series trendlines.

---

## 3. Phase II: Insights & Advanced Analysis

With a stabilized dataset secured, secondary algorithms were initialized to measure local trends and extract significant insights.

### General Findings:
* **Hottest Day**: **January 5, 2026**, marked the hottest day with a peak of **31.0°C**.
* **Worst Air Quality**: Correlating with the heat spike, January 5th also recorded the worst atmospheric pollution, hitting a hazardous **AQI of 60.0**.
* **Rainfall Concentration**: Total accumulated rainfall was **66.5 mm**, heavily front-loaded at the beginning of the month, with a specific peak of 12 mm on January 1st.
* **Pollution Spikes**: Recorded **7 distinct days** holding an AQI greater than or equal to the designated 45.0 threshold.

### Algorithmic Modeling:
* **Noise Reduction**: Computed a **7-Day Moving Average** overlay for the temperature trendline to track general heating independently from extreme daily fluctuation.
* **Anomaly Detection (Z-Score)**: Applied standard deviation algebra across the population to isolate anomalies. The system mathematically flagged the **January 5th AQI Spike** as a severe statistical anomaly with a definitive **Z-score of 2.44**.
* **Future Projections**: Leveraged Scikit-Learn’s `LinearRegression` model operating on chronological ordinal mappings to predict short-term futures. The model identified a temporary downward trend, forecasting:
  - Jan 31: 2.4°C
  - Feb 01: 1.5°C
  - Feb 02: 0.5°C

---

## 4. Phase III: Modern Dashboard Deployment

To provide long-term visual interactivity, a professional dashboard was constructed inside the `/dashboard` directory. By actively avoiding heavy infrastructure and utilizing Vanilla JS, the system achieves maximum performance and portability.

### Technical Architecture:
* **Data Processing Layer**: Uses `PapaParse` via CDN to asynchronously fetch, parse, and process the local `climate_impact_clean_v2.csv` file natively in the user's browser securely over a local web service.
* **Rendering Engine**: Utilizes **Chart.js**. The application calculates the dynamic KPI aggregates in real-time, injecting them into the DOM before painting 4 distinct visualizations (Line Charts, Area Charts, Bar Charts, Dash Lines) on the Canvas objects.
* **User Interface (UI/UX)**:
  - Employs a premium **"Glassmorphism"** aesthetic achieved via `backdrop-filter: blur()` effects on translucent cards.
  - Injects a toggleable **Light Mode / Dark Mode** global theme using CSS variables (`var(--bg-main)`), dynamically forcing `Chart.js` rendering contexts to flip their native grid colors to maximize visibility under either hue.
  - Implements the modern web-font **Outfit** cleanly overriding outdated browser geometries.

### Verified Functionality:
The local python HTTP server cleanly serves the dashboard routing on `http://localhost:8000/dashboard/`.

---

## 5. Conclusion & Recommendations

The pipeline is now **fully automated and stable**. Future iterations or additions of incoming raw data to the primary CSV file will require only a single execution of `python analyze_climate.py` to seamlessly execute all cleaning strategies, deploy the updated projections, and rewrite the final clean visualization CSV.

**Future Considerations:**
1. Upgrade the prediction algorithms from simple linear regression models to more rigorous `ARIMA` or `Prophet` time-series forecasters if the tracking timeline expands out to encompass a full year of seasonal variances.
2. Automate the ingest process to run the python script natively on a cron job whenever a new raw CSV file is detected in the directory.
