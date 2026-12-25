"""Simulation Engine: the learning loop from recall to memory update."""
from .storage import Storage


def run_study(storage: Storage, responder, personas: list[dict], feature: str,
              description: str, on_progress=None) -> tuple[int | None, list[dict], list[str]]:
    """Simulate every persona. Returns (study_id, results, errors)."""
    feature, description = feature.strip(), description.strip()
    if not feature:
        raise ValueError("Enter a feature name.")
    if not personas:
        raise ValueError("Select at least one synthetic user.")

    storage.save_personas(personas)
    results, errors = [], []
    for number, persona in enumerate(personas, 1):
        memories = storage.recall(persona["id"])
        try:
            feedback = responder.respond(persona, feature, description, memories)
        except Exception as exc:  # report failures; never invent a reply in their place
            errors.append(f"{persona['name']} ({persona['segment']}): {exc}")
            if len(errors) >= 3 and not results:
                break  # most likely a bad key, model name or quota
        else:
            results.append({
                **feedback,
                "persona_id": persona["id"], "name": persona["name"],
                "segment": persona["segment"], "age": persona["age"],
                "memories_used": len(memories),
            })
        if on_progress:
            on_progress(number / len(personas))

    study_id = storage.save_study(feature, description, responder.mode, results) if results else None
    return study_id, results, errors
