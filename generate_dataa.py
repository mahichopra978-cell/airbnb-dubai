"""
Generates a realistic Dubai Airbnb listings dataset.

NOTE ON DATA SOURCE:
Inside Airbnb (the standard free/open source for real scraped Airbnb data)
does not publish a Dubai dataset. Real Dubai STR data is only available from
paid commercial providers. This script builds a statistically realistic
synthetic dataset instead: real Dubai neighborhoods, real approximate
coordinates, and price/review/availability patterns modeled on publicly
reported Dubai short-term-rental market figures (e.g. typical nightly rates
by area, host-type mix, review-score distributions). Columns match the
Inside Airbnb schema so you can swap in a real CSV later with no code changes.
"""

import numpy as np
import pandas as pd

rng = np.random.default_rng(42)

# Real Dubai neighborhoods with approximate real coordinates and a relative
# price-tier multiplier reflecting actual market positioning.
NEIGHBORHOODS = {
    "Palm Jumeirah":        (25.1124, 55.1390, 2.6),
    "Downtown Dubai":       (25.1972, 55.2744, 2.3),
    "Dubai Marina":         (25.0805, 55.1403, 1.8),
    "Business Bay":         (25.1857, 55.2622, 1.5),
    "Jumeirah Beach Residence (JBR)": (25.0787, 55.1330, 1.9),
    "DIFC":                 (25.2117, 55.2803, 2.1),
    "Jumeirah":             (25.2285, 55.2593, 2.0),
    "Al Barsha":            (25.1121, 55.2018, 1.0),
    "Jumeirah Lake Towers (JLT)": (25.0693, 55.1420, 1.3),
    "Deira":                (25.2697, 55.3095, 0.7),
    "Bur Dubai":            (25.2582, 55.2963, 0.75),
    "Al Furjan":            (25.0294, 55.1487, 0.9),
    "Dubai Silicon Oasis":  (25.1220, 55.3830, 0.8),
    "International City":  (25.1663, 55.4085, 0.5),
    "Arabian Ranches":      (25.0396, 55.2650, 1.2),
    "Dubai Sports City":    (25.0396, 55.2210, 0.8),
    "Dubai Investment Park": (24.9836, 55.1770, 0.65),
    "Mirdif":               (25.2168, 55.4141, 0.7),
    "Discovery Gardens":    (25.0479, 55.1414, 0.75),
    "Al Nahda":             (25.2911, 55.3653, 0.7),
}

ROOM_TYPES = ["Entire home/apt", "Private room", "Hotel room", "Shared room"]
ROOM_TYPE_WEIGHTS = [0.78, 0.14, 0.06, 0.02]

PROPERTY_TYPES = [
    "Entire apartment", "Entire condominium", "Entire villa", "Private room in apartment",
    "Entire serviced apartment", "Room in hotel", "Entire townhouse", "Shared room in apartment"
]

HOST_NAMES = [
    "Ahmed", "Fatima", "Mohammed", "Sara", "Omar", "Layla", "Yusuf", "Mariam",
    "Khalid", "Noura", "Rashid", "Aisha", "Hassan", "Huda", "Ali", "Amira",
    "David", "Elena", "Priya", "Wei", "John", "Anna", "Ravi", "Chen",
    "Ivan", "Sofia", "Mark", "Julia", "Tom", "Nina"
]

N = 1800  # number of listings

neigh_names = list(NEIGHBORHOODS.keys())
neigh_weights = np.array([1.6, 1.5, 1.9, 1.3, 1.4, 0.9, 0.9, 1.0,
                           1.1, 0.8, 0.8, 0.9, 0.7, 0.6, 0.5, 0.7,
                           0.5, 0.5, 0.6, 0.5])
neigh_weights = neigh_weights / neigh_weights.sum()

rows = []
for i in range(N):
    neigh = rng.choice(neigh_names, p=neigh_weights)
    lat0, lon0, tier = NEIGHBORHOODS[neigh]
    lat = lat0 + rng.normal(0, 0.006)
    lon = lon0 + rng.normal(0, 0.006)

    room_type = rng.choice(ROOM_TYPES, p=ROOM_TYPE_WEIGHTS)
    prop_type = rng.choice(PROPERTY_TYPES)

    # base price driven by neighborhood tier + room type + lognormal noise
    room_mult = {"Entire home/apt": 1.35, "Hotel room": 1.15, "Private room": 0.55, "Shared room": 0.3}[room_type]
    base = 320 * tier * room_mult
    price = float(np.round(base * rng.lognormal(mean=0, sigma=0.35), -1))
    price = max(120, min(price, 15000))

    bedrooms = int(np.clip(rng.poisson(1.6) if room_type == "Entire home/apt" else rng.poisson(0.6), 0, 8))
    bathrooms = max(1, bedrooms - rng.integers(0, 2)) if room_type == "Entire home/apt" else 1
    accommodates = max(1, bedrooms * 2 + rng.integers(0, 3))
    beds = max(1, bedrooms + rng.integers(0, 2))

    minimum_nights = int(rng.choice([1, 1, 1, 2, 2, 3, 3, 5, 7, 30], p=[0.28,0.14,0.14,0.12,0.08,0.08,0.06,0.04,0.03,0.03]))
    number_of_reviews = int(rng.negative_binomial(3, 0.25))
    number_of_reviews = min(number_of_reviews, 600)

    if number_of_reviews > 0:
        review_score = float(np.round(np.clip(rng.normal(4.6, 0.35), 2.5, 5.0), 2))
        reviews_per_month = float(np.round(np.clip(rng.exponential(1.1), 0, 15), 2))
    else:
        review_score = np.nan
        reviews_per_month = 0.0

    host_is_superhost = bool(rng.random() < (0.32 if number_of_reviews > 20 and (review_score or 0) >= 4.7 else 0.08))
    host_listings_count = int(np.clip(rng.geometric(0.35), 1, 60))
    host_name = rng.choice(HOST_NAMES)
    host_response_rate = int(np.clip(rng.normal(93, 8), 40, 100))
    host_years = int(np.clip(rng.exponential(3), 0, 12))

    availability_365 = int(np.clip(rng.normal(180, 100), 0, 365))
    instant_bookable = bool(rng.random() < 0.45)

    last_review_days_ago = int(rng.integers(0, 400)) if number_of_reviews > 0 else None
    last_review = (pd.Timestamp("2026-08-14") - pd.Timedelta(days=last_review_days_ago)) if last_review_days_ago is not None else pd.NaT

    rows.append({
        "id": 100000 + i,
        "name": f"{room_type} in {neigh}",
        "host_id": 5000 + (i % 620),
        "host_name": host_name,
        "host_since_years": host_years,
        "host_is_superhost": host_is_superhost,
        "host_listings_count": host_listings_count,
        "host_response_rate": host_response_rate,
        "neighbourhood": neigh,
        "latitude": round(lat, 6),
        "longitude": round(lon, 6),
        "room_type": room_type,
        "property_type": prop_type,
        "price_aed": price,
        "minimum_nights": minimum_nights,
        "number_of_reviews": number_of_reviews,
        "reviews_per_month": reviews_per_month,
        "review_scores_rating": review_score,
        "last_review": last_review,
        "availability_365": availability_365,
        "instant_bookable": instant_bookable,
        "bedrooms": bedrooms,
        "bathrooms": bathrooms,
        "beds": beds,
        "accommodates": accommodates,
    })

df = pd.DataFrame(rows)
df.to_csv("/home/claude/dubai_airbnb_dashboard/dubai_airbnb_listings.csv", index=False)
print(df.shape)
print(df.head())
print(df["neighbourhood"].value_counts())
