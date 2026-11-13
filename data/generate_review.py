import json, random
random.seed(42)
CITIES = ["Kandy", "Galle", "Colombo", "Nuwara Eliya", "Ella", "Sigiriya"]
POS = ["Friendly staff", "great view", "very clean", "good value", "peaceful location", "highly recommended"]
NEG = ["noisy rooms", "dirty bathroom", "rude staff", "slow service", "overpriced"]

def make_rating():
    r = random.choice([1, 1.5, 2, 2.5, 3, 3.5, 4, 4.5, 5, 5, 4.5, 4])
    x = random.random()
    if x < 0.04: return "N/A"
    if x < 0.08: return random.choice([0, 11, -1])
    if x < 0.12: return None
    if x < 0.30: return str(r)            # type drift: "4.5" as text
    return r

def make_text(r):
    good = isinstance(r, (int, float)) and r >= 3.5
    words = random.sample(POS if good else NEG, 3)
    return ", ".join(words) + "."

def make_date():
    y, m, d = random.choice([2023, 2024]), random.randint(1, 12), random.randint(1, 28)
    return f"{y}-{m:02d}-{d:02d}" if random.random() < 0.7 else f"{d:02d}/{m:02d}/{y}"

hotels = []
for i in range(300):
    hid = f"H-{1000+i}"
    reviews = []
    for j in range(random.randint(30, 90)):
        r = make_rating()
        rev = {"review_id": f"{hid}-R{j:03d}", "user": f"u{random.randint(1,2000)}",
               "rating": r, "text": make_text(r), "date": make_date()}
        if random.random() < 0.5: rev["tags"] = [random.choice(["family", "business", "couple"])]
        if random.random() < 0.7: rev["helpful_votes"] = random.randint(0, 30)
        if random.random() < 0.1: del rev["rating"]          # missing key
        reviews.append(rev)
        if random.random() < 0.01: reviews.append(dict(rev))  # exact duplicate
    hotels.append({"hotel_id": hid, "name": f"Royal Inn {i}",
                   "location": {"city": random.choice(CITIES),
                                "lat": round(random.uniform(5.9, 9.8), 4),
                                "lon": round(random.uniform(79.8, 81.8), 4)},
                   "stars": random.randint(1, 5), "reviews": reviews})

for f in range(5):
    with open(f"data/raw/hotels_{f:02d}.jsonl", "w") as out:
        for k, h in enumerate(hotels[f*60:(f+1)*60]):
            line = json.dumps(h)
            if k == 10: line = line[: len(line)//2]          # corrupt line (cut in half)
            out.write(line + "\n")
print("done")