# 🏙️ Dubai Airbnb Dashboard (Streamlit)

An interactive dashboard exploring Dubai's short-term rental market: pricing, map of listings, neighbourhood comparisons, review/host trends, and a filterable data explorer.

## ⚠️ About the data
There is no free, real, "Inside Airbnb"-style dataset for Dubai — Inside Airbnb covers ~100 cities and Dubai isn't one of them. Real Dubai listing data is only sold by paid providers (Bright Data, Airbtics, AirROI, etc.).

So `dubai_airbnb_listings.csv` here is a **realistic synthetic dataset**: real Dubai neighbourhoods and coordinates, with prices/reviews/availability generated to match publicly reported Dubai STR market patterns (e.g. Palm Jumeirah/Downtown/Marina commanding the highest nightly rates, entire-home listings dominating, etc).

**To use real data instead:** buy/export a Dubai Airbnb CSV from a provider above (or scrape your own, respecting Airbnb's terms), rename its columns to match the schema below, save it as `dubai_airbnb_listings.csv` in this folder, and the dashboard will work unchanged.

### Expected columns
`id, name, host_id, host_name, host_since_years, host_is_superhost, host_listings_count, host_response_rate, neighbourhood, latitude, longitude, room_type, property_type, price_aed, minimum_nights, number_of_reviews, reviews_per_month, review_scores_rating, last_review, availability_365, instant_bookable, bedrooms, bathrooms, beds, accommodates`

## 📁 Files
- `app.py` — the Streamlit dashboard
- `generate_data.py` — script that generated the synthetic dataset (re-run to regenerate/change size)
- `dubai_airbnb_listings.csv` — the dataset (1,800 listings)
- `requirements.txt` — Python dependencies

## ▶️ Run locally
```bash
pip install -r requirements.txt
streamlit run app.py
```
Then open the local URL Streamlit prints (usually `http://localhost:8501`).

## 🌍 Get a real public link (free, ~2 minutes)
Streamlit Community Cloud is the easiest way to get a shareable `https://...streamlit.app` link:

1. Create a free GitHub account if you don't have one, and a new repository.
2. Upload these 4 files (`app.py`, `requirements.txt`, `dubai_airbnb_listings.csv`, `generate_data.py`) to the repo.
3. Go to **share.streamlit.io** and sign in with GitHub.
4. Click **"New app"**, pick your repo/branch, set the main file to `app.py`, and click **Deploy**.
5. In ~1-2 minutes you'll get a public link like `https://your-app-name.streamlit.app` that you can share with anyone.

Alternative hosts: Hugging Face Spaces (Streamlit SDK), Render, or Railway all work the same way — push these files, point them at `app.py`.

## ✨ Dashboard features
- KPI summary (listings, avg/median price, avg rating, superhost share)
- Interactive map (price-colored, size-by-capacity)
- Price distribution, price by room type, price by neighbourhood, price vs. bedrooms
- Neighbourhood comparison table + treemap + availability chart
- Review score distribution, superhost price premium, top hosts table
- Full filterable data table with CSV export
- Sidebar filters: neighbourhood, room type, price range, bedrooms, superhost, instant book, min reviews
