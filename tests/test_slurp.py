from slurp.analysis import summarise
from slurp.engine import run_study
from slurp.personas import SEGMENTS, generate_personas
from slurp.responders import DemoResponder
from slurp.storage import Storage


def test_personas_match_segment_ranges():
    for p in generate_personas(list(SEGMENTS), 3, seed=1):
        low, high = SEGMENTS[p["segment"]]["age"]
        assert low <= p["age"] <= high


def test_memory_is_used_in_the_next_study(tmp_path):
    store = Storage(tmp_path / "t.db")
    people = generate_personas(["Student"], 2, seed=2)
    _, first, errors = run_study(store, DemoResponder(), people, "Discount", "10% coupon")
    assert not errors and all(r["memories_used"] == 0 for r in first)
    study_id, second, _ = run_study(store, DemoResponder(), people, "Express delivery", "")
    assert all(r["memories_used"] == 1 for r in second)
    assert summarise(store.study_results(study_id))["responses"] == 2


def test_failures_are_reported_not_invented(tmp_path):
    class Broken:
        mode = "broken"

        def respond(self, *args):
            raise RuntimeError("bad key")

    store = Storage(tmp_path / "t.db")
    study_id, results, errors = run_study(
        store, Broken(), generate_personas(["Student"], 5), "X", "")
    assert study_id is None and results == [] and len(errors) == 3
