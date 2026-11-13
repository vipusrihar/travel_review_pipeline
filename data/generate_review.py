# """Generate a synthetic, deliberately messy travel-review dataset (nested JSON lines).
# Run:  python data/generate_reviews.py   ->  data/raw/hotels_00.jsonl ... hotels_04.jsonl
# Seeded, so every student gets identical files."""
import json, random, os
from datetime import date, timedelta
random.seed(42)
OUT = os.path.join(os.path.dirname(__file__), "raw"); os.makedirs(OUT, exist_ok=True)
CITIES = {"Kandy": (7.29, 80.63), "Colombo": (6.93, 79.85), "Galle": (6.03, 80.22),
          "Ella": (6.87, 81.05), "Sigiriya": (7.96, 80.76), "Nuwara Eliya": (6.97, 80.78)}
CITY_BIAS = {"Kandy": .1, "Colombo": -.15, "Galle": .2, "Ella": .25, "Sigiriya": 0, "Nuwara Eliya": .05}
POS = ["great view", "friendly staff", "very clean", "excellent breakfast", "peaceful location",
       "comfortable bed", "amazing service", "lovely garden", "good value", "highly recommended"]
NEG = ["noisy at night", "dirty bathroom", "rude staff", "slow service", "overpriced",
       "uncomfortable bed", "poor wifi", "cold shower", "disappointing breakfast", "would not return"]
NEU = ["average stay", "close to the station", "small room", "ok location", "standard hotel"]
TAGS = ["family", "couple", "solo", "business", "scenic", "budget", "luxury"]
START = date(2023, 1, 1)

def make_text(r):
    k = random.randint(2, 4)
    pool = POS if r >= 4 else NEG if r <= 2 else NEU + random.sample(POS, 2) + random.sample(NEG, 2)
    return (", ".join(random.sample(pool, min(k, len(pool)))) + ".").capitalize()

def make_review(hid, n, quality, bias, city):
    r = min(5, max(1, round(random.gauss(3.6 + quality + bias, 1.0) * 2) / 2))
    d = START + timedelta(days=random.randint(0, 900))
    rev = {"review_id": f"{hid}-R{n:03d}", "user": f"u{random.randint(1, 4000)}", "rating": r,
           "text": make_text(r), "date": d.isoformat()}
    if random.random() < .6: rev["tags"] = random.sample(TAGS, random.randint(1, 3))
    if random.random() < .5: rev["helpful_votes"] = random.randint(0, 25)
    x = random.random()                                   # inject quality problems
    if x < .03: rev["rating"] = str(r)                    # type drift: "4.5"
    elif x < .05: rev["rating"] = "N/A"                   # unusable text value
    elif x < .06: rev["rating"] = random.choice([0, 11, -1])   # out of range
    elif x < .10: rev["rating"] = None                    # explicit null
    elif x < .15: del rev["rating"]                       # missing key
    if random.random() < .03:                             # inconsistent date format
        rev["date"] = d.strftime("%d/%m/%Y")
    return rev

hotels = []
for i in range(300):
    city = random.choice(list(CITIES)); hid = f"H-{1000+i}"
    lat, lon = CITIES[city]; q = random.gauss(0, .35)
    revs = [make_review(hid, n, q, CITY_BIAS[city], city) for n in range(random.randint(30, 90))]
    revs += [dict(random.choice(revs)) for _ in range(int(len(revs) * .02))]   # exact duplicates
    hotels.append({"hotel_id": hid, "name": f"{random.choice(['Lakeview','Hilltop','Palm','Royal','Sunrise','Misty'])} {random.choice(['Inn','Resort','Villa','Lodge','Residency'])} {i}",
                   "location": {"city": city, "lat": round(lat + random.uniform(-.05, .05), 4), "lon": round(lon + random.uniform(-.05, .05), 4)},
                   "stars": random.choice([2, 3, 3, 4, 4, 5]), "reviews": revs})
files = [open(f"{OUT}/hotels_{k:02d}.jsonl", "w") for k in range(5)]
for i, h in enumerate(hotels):
    line = json.dumps(h)
    if random.random() < .01: line = line[: len(line) // 2]          # corrupt (truncated) line
    files[i % 5].write(line + "\n")
for f in files: f.close()
print("hotels:", len(hotels), "reviews (incl. dups):", sum(len(h["reviews"]) for h in hotels))








# import json, random
# random.seed(42)
# CITIES = ["Kandy", "Galle", "Colombo", "Nuwara Eliya", "Ella", "Sigiriya"]
# POS = ["Friendly staff", "great view", "very clean", "good value", "peaceful location", "highly recommended"]
# NEG = ["noisy rooms", "dirty bathroom", "rude staff", "slow service", "overpriced"]

# def make_rating():
#     r = random.choice([1, 1.5, 2, 2.5, 3, 3.5, 4, 4.5, 5, 5, 4.5, 4])
#     x = random.random()
#     if x < 0.04: return "N/A"
#     if x < 0.08: return random.choice([0, 11, -1])
#     if x < 0.12: return None
#     if x < 0.30: return str(r)            # type drift: "4.5" as text
#     return r

# def make_text(r):
#     good = isinstance(r, (int, float)) and r >= 3.5
#     words = random.sample(POS if good else NEG, 3)
#     return ", ".join(words) + "."

# def make_date():
#     y, m, d = random.choice([2023, 2024]), random.randint(1, 12), random.randint(1, 28)
#     return f"{y}-{m:02d}-{d:02d}" if random.random() < 0.7 else f"{d:02d}/{m:02d}/{y}"

# hotels = []
# for i in range(300):
#     hid = f"H-{1000+i}"
#     reviews = []
#     for j in range(random.randint(30, 90)):
#         r = make_rating()
#         rev = {"review_id": f"{hid}-R{j:03d}", "user": f"u{random.randint(1,2000)}",
#                "rating": r, "text": make_text(r), "date": make_date()}
#         if random.random() < 0.5: rev["tags"] = [random.choice(["family", "business", "couple"])]
#         if random.random() < 0.7: rev["helpful_votes"] = random.randint(0, 30)
#         if random.random() < 0.1: del rev["rating"]          # missing key
#         reviews.append(rev)
#         if random.random() < 0.01: reviews.append(dict(rev))  # exact duplicate
#     hotels.append({"hotel_id": hid, "name": f"Royal Inn {i}",
#                    "location": {"city": random.choice(CITIES),
#                                 "lat": round(random.uniform(5.9, 9.8), 4),
#                                 "lon": round(random.uniform(79.8, 81.8), 4)},
#                    "stars": random.randint(1, 5), "reviews": reviews})

# for f in range(5):
#     with open(f"data/raw/hotels_{f:02d}.jsonl", "w") as out:
#         for k, h in enumerate(hotels[f*60:(f+1)*60]):
#             line = json.dumps(h)
#             if k == 10: line = line[: len(line)//2]          # corrupt line (cut in half)
#             out.write(line + "\n")
# print("done")