# Pharma Intelligence - Cloud Preparation Copy

This is a separate copy for cloud deployment preparation. The original local project is not modified.

## Safety cleanup performed
- Removed `.streamlit/secrets.toml` (OAuth credentials were present in the uploaded archive).
- Removed real sales and payment datasets, inventory workbook, output files, and local environment.
- Added a restrictive `.gitignore` to prevent accidental data/credential uploads.

## Important
This copy is **not yet ready to deploy**. The app currently relies on local sales data, a payment report, and Gmail-based inventory loading. Demo data providers and a cloud-safe demo mode must be implemented and tested before deployment.

## Main app
`streamlit run app.py`
