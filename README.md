# Predictive Logistics for Mandatory Biometric Updates (UIDAI Hackathon 2026)

**Team ID:** UIDAI_13690  

## Overview

This project addresses the "Compliance Crisis" in mandatory biometric updates for children aged 5 and 15. Using data intelligence, we have developed a **Lag Analysis Model** that reconciles historical enrolment data (Demand) with current update activity (Supply) to forecast district-level bottlenecks one year in advance.

Our goal is to transform logisitics from reactive to proactive, ensuring enrolment kits are deployed to "Crisis Districts" before queues form.

## Repository Contents

- **`analysis.py`**: The core lag analysis script. It processes enrolment and biometric update datasets to identify compliance gaps, calculate "At-Risk" populations, and generate visualizations.
- **`Project_Report_UIDAI_13690.docx`**: The generated project report containing the Executive Summary, Methodology, Insights, and the appended analysis code.
- **`chart1_crisis_forecast.png`**: Visualization of the top 10 districts forecasted to face critical backlogs.
- **`chart2_national_trend.png`**: Distribution of national compliance rates.
- **`api_data_aadhar_enrolment/`**: Historical enrolment data used for "Expected Demand".
- **`api_data_aadhar_biometric/`**: Update data used for "Actual Supply".

## Setup & Usage

### Prerequisites

- Python 3.8+
- Required libraries:
  ```bash
  pip install -r requirements.txt
  ```

### Running the Analysis

To re-run the analysis and generate new charts:

```bash
python analysis.py
```

This will:
1. Load data from the `api_data_*` directories.
2. Perform the compliance gap analysis.
3. Print key metrics to the console.
4. Save updated plots (`chart1_crisis_forecast.png`, `chart2_national_trend.png`).

---
*Submitted for UIDAI Hackathon 2026*
