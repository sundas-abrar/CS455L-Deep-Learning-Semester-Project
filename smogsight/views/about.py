import streamlit as st

TEXT = """
### Dataset
12,450 daily records, ten cities, 5 August 2022 to 31 December 2025, from the
[pakData collection](https://github.com/junaidaslam2006/pakData). **CC BY 4.0**, attribution to
**Open-Meteo** and **Copernicus** (CAMS, ERA5).

Cities: Faisalabad, Gujranwala, Hyderabad, Islamabad, Karachi, Lahore, Multan, Peshawar, Quetta, Rawalpindi.

### Method
Missing targets removed · scaling fitted on training data only · 7-day windows within each city ·
chronological split (train to 22 Dec 2024, validation to 27 Jun 2025, then test).

### CAMS estimates are not sensor readings
CAMS is an atmospheric model on a coarse grid. It can miss local, street-level pollution.

### Limitations
- Nine distinct PM2.5 series: Islamabad and Rawalpindi are identical.
- The test period has no spring, and winter covers December only.
- Forecasts often lag sudden changes.
- Live forecasts use a different weather source from training and are not yet verified.
- Not a health advisory service.
"""


def render():
    st.title("About the Data")
    st.markdown(TEXT)
