from concurrent.futures import ThreadPoolExecutor
from app import book, reset_db

USERS = ["An", "Binh", "Chi", "Dung", "Em"]

for mode in ("unsafe", "safe"):
    reset_db()
    with ThreadPoolExecutor(len(USERS)) as pool:
        results = list(pool.map(lambda u: book("A1", u, mode), USERS))
    winners = [u for u, ok in zip(USERS, results) if ok]
    print(f"{mode}: {len(winners)} user(s) got seat A1: {winners}")
