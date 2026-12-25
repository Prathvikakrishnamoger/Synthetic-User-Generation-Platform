"""Persona Generator: builds synthetic customer profiles."""
import random
import uuid

SEGMENTS = {
    "Student": {
        "age": (18, 25), "budget": (3000, 12000),
        "interests": ["gaming", "fashion", "music", "food", "fitness", "tech"],
        "preferences": ["discounts", "easy returns", "pay later", "free delivery", "student offers"],
    },
    "Working professional": {
        "age": (23, 45), "budget": (15000, 60000),
        "interests": ["tech", "travel", "fitness", "books", "home decor", "food"],
        "preferences": ["fast delivery", "quality", "simple checkout", "reliability", "easy returns"],
    },
    "Business owner": {
        "age": (28, 58), "budget": (40000, 200000),
        "interests": ["office supplies", "tech", "travel", "home decor", "books"],
        "preferences": ["bulk savings", "GST invoice", "reliability", "fast delivery", "priority support"],
    },
    "Homemaker": {
        "age": (25, 60), "budget": (8000, 40000),
        "interests": ["groceries", "home decor", "cooking", "fashion", "health"],
        "preferences": ["value for money", "easy returns", "free delivery", "quality", "cash on delivery"],
    },
    "Retiree": {
        "age": (60, 78), "budget": (8000, 35000),
        "interests": ["health", "books", "gardening", "cooking", "travel"],
        "preferences": ["simple checkout", "phone support", "reliability", "cash on delivery", "easy returns"],
    },
}

NAMES = ["Aarav", "Diya", "Kabir", "Ananya", "Rohan", "Meera", "Vikram", "Sana", "Arjun",
         "Priya", "Imran", "Neha", "Joseph", "Lakshmi", "Harpreet", "Tara"]

TRAITS = ["price-conscious", "curious early adopter", "cautious", "busy and impatient",
          "loyal", "sceptical of offers"]


def generate_persona(segment: str, rng: random.Random) -> dict:
    spec = SEGMENTS[segment]
    return {
        "id": uuid.uuid4().hex[:8],
        "name": rng.choice(NAMES),
        "segment": segment,
        "age": rng.randint(*spec["age"]),
        "monthly_budget": rng.randrange(spec["budget"][0], spec["budget"][1] + 1, 500),
        "interests": rng.sample(spec["interests"], 3),
        "preferences": rng.sample(spec["preferences"], 2),
        "trait": rng.choice(TRAITS),
    }


def generate_personas(segments: list[str], per_segment: int, seed: int | None = None) -> list[dict]:
    rng = random.Random(seed)
    return [generate_persona(s, rng) for s in segments for _ in range(per_segment)]
