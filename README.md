# UFO Sightings Dashboard

An exploratory data analysis and Streamlit dashboard of UFO sighting reports from NUFORC.

## About the project

- **Data:** UFO sightings reported to NUFORC, downloaded from Kaggle (https://www.kaggle.com/datasets/bitterfq/nufroc-ufo-sightings)
- **Notebook:** `UFO_Sightings_EDA.ipynb` has the cleaning, univariate and bivariate analysis, and my answers to 8 questions
- **Dashboard:** `app.py` has filters, key numbers, 7 interactive graphs, a findings section and a raw-data checkbox

## How to run

pip install -r requirements.txt
streamlit run app.py

## Live app

(https://ufo-sightings-dashboard.streamlit.app/)
## Conclusion

### Key findings

1. **Shape:** Triangle is the most reported shape, making up 19.7% of sightings with a known shape.
2. **Time of day:** 56.2% of sightings happen between 6 PM and midnight, and 21:00 is the busiest hour.
3. **Season and year:** August is the busiest month, and 2023 is the year with the most sightings.

### Suggestion

Anyone who wants to spot a UFO should watch the sky in the evening, around 21:00, and especially in August.

### Limits

- These are reports, not proof of UFOs. The peaks may only show when people are outside looking at a dark sky.
- The sample is small: 1,065 sightings after cleaning.
- The original file had no useful numeric columns, so Year, Month, Hour and Summary_Length were created from the date and description.