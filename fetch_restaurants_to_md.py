from pathlib import Path
from pymongo import MongoClient

MONGO_URI = "mongodb://localhost:27017"
DB_NAME = "menufit"
COLLECTION_NAME = "restaurants"
LIMIT = 3

KNOWLEDGE_DIR = Path(__file__).parent / "knowledge-base"
PROJECTION = {
    "_id": 0,
    "restaurantName": 1,
    "country": 1,
    "aliases": 1,
    "compactNutritionData": 1,
}


def restaurant_to_markdown(doc: dict) -> str:
    name = doc.get("restaurantName", "Unknown")
    country = doc.get("country", "") or ""
    aliases = doc.get("aliases") or []
    aliases_str = ", ".join(aliases) if aliases else "None"
    nutrition = doc.get("compactNutritionData", "") or ""

    return (
        f"# {name}\n\n"
        f"**Country:** {country}\n\n"
        f"**Aliases:** {aliases_str}\n\n"
        f"## Nutrition Data\n\n"
        f"{nutrition}\n"
    )


def main() -> None:
    client = MongoClient(MONGO_URI)
    try:
        collection = client[DB_NAME][COLLECTION_NAME]
        docs = list(collection.find({}, PROJECTION).limit(LIMIT))
    finally:
        client.close()

    if not docs:
        print(f"No restaurants found in {DB_NAME}.{COLLECTION_NAME}")
        return

    KNOWLEDGE_DIR.mkdir(exist_ok=True)
    for doc in docs:
        name = doc["restaurantName"]
        md_path = KNOWLEDGE_DIR / f"{name}.md"
        md_path.write_text(restaurant_to_markdown(doc), encoding="utf-8")
        print(f"✓ {name} → {md_path.name}")

    print(f"\nWrote {len(docs)} restaurant(s) to {KNOWLEDGE_DIR}")


if __name__ == "__main__":
    main()
