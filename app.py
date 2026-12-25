"""SLURP: Synthetic User Generation for Product Feedback (Streamlit UI)."""
import json
import os

import pandas as pd
import streamlit as st
from dotenv import load_dotenv

from slurp.analysis import summarise
from slurp.engine import run_study
from slurp.personas import SEGMENTS, generate_personas
from slurp.responders import DEFAULT_MODEL, DemoResponder, GeminiResponder
from slurp.storage import Storage

load_dotenv()
st.set_page_config(page_title="SLURP", page_icon="🛍️", layout="wide")
storage = Storage(os.getenv("SLURP_DB", "data/slurp.db"))

with st.sidebar:
    st.header("Settings")
    env_key = os.getenv("GEMINI_API_KEY", "")
    typed_key = st.text_input("Gemini API key", type="password",
                              help="Kept only for this session. Or put GEMINI_API_KEY in a .env file.")
    api_key = typed_key or env_key
    model = st.text_input("Gemini model", os.getenv("GEMINI_MODEL", DEFAULT_MODEL))
    if api_key:
        st.success("AI mode: replies come from Gemini.")
    else:
        st.warning("Demo mode: replies come from simple keyword rules, not AI.")
    st.divider()
    confirm = st.checkbox("I want to erase all users and memory")
    if st.button("Reset data", disabled=not confirm):
        storage.reset()
        st.session_state.clear()
        st.rerun()

st.title("🛍️ SLURP")
st.caption("Synthetic User Generation for Product Feedback · "
           "Test an idea on synthetic shoppers before launching it")

study_tab, report_tab, users_tab = st.tabs(["New study", "Report", "Users & memory"])

with study_tab:
    with st.form("study"):
        feature = st.text_input("Feature or offer", placeholder="Free delivery on your order today")
        description = st.text_area("Details",
                                   placeholder="Who it applies to, any price, how it works")
        segments = st.multiselect("Customer types", list(SEGMENTS),
                                  default=["Student", "Working professional", "Business owner"])
        per_segment = st.slider("Users per type", 1, 5, 2)
        reuse = st.checkbox("Reuse saved users, so they remember earlier studies", value=True)
        submitted = st.form_submit_button("Run simulation", type="primary")

    if submitted:
        if not feature.strip() or not segments:
            st.error("Enter a feature and pick at least one customer type.")
        else:
            people = []
            for segment in segments:
                saved = storage.list_personas([segment])[:per_segment] if reuse else []
                people += saved + generate_personas([segment], per_segment - len(saved))
            responder = GeminiResponder(api_key, model) if api_key else DemoResponder()
            bar = st.progress(0.0, "Simulating customers...")
            study_id, results, errors = run_study(
                storage, responder, people, feature, description,
                on_progress=lambda f: bar.progress(f, "Simulating customers..."))
            bar.empty()
            if errors:
                st.error(f"{len(errors)} reply(ies) failed. First error: {errors[0]}")
            if study_id:
                st.session_state["study_id"] = study_id
                st.success(f"{len(results)} replies collected. Open the Report tab.")
                for r in results:
                    with st.chat_message("user"):
                        st.markdown(f"**{r['name']}** · {r['segment']}, {r['age']} · "
                                    f"{'★' * r['rating']}{'☆' * (5 - r['rating'])}")
                        st.write(r["comment"])
                        st.caption(f"{r['action']} · remembered {r['memories_used']} earlier reply(ies)")

with report_tab:
    studies = storage.list_studies()
    if not studies:
        st.info("No studies yet. Run one from the New study tab.")
    else:
        ids = [s["id"] for s in studies]
        lookup = {s["id"]: s for s in studies}
        current = st.session_state.get("study_id", ids[0])
        chosen = st.selectbox("Study", ids, index=ids.index(current) if current in ids else 0,
                              format_func=lambda i: f"#{i} · {lookup[i]['feature']} · {lookup[i]['mode']}")
        report = summarise(storage.study_results(chosen))
        a, b, c = st.columns(3)
        a.metric("Replies", report["responses"])
        b.metric("Average rating", f"{report['average']} / 5")
        c.metric("Positive (4 or 5)", f"{report['positive_pct']}%")
        left, right = st.columns(2)
        with left:
            st.subheader("Rating by customer type")
            st.bar_chart(report["by_segment"], horizontal=True)
        with right:
            st.subheader("Sentiment")
            st.bar_chart(report["sentiment"], horizontal=True)
        st.subheader("Top concerns")
        if report["concerns"].empty:
            st.write("No concerns raised.")
        for concern, count in report["concerns"].items():
            st.write(f"- {concern} ({count})")
        table = report["table"][["name", "segment", "rating", "action", "comment",
                                 "concern", "suggestion"]]
        st.subheader("All replies")
        st.dataframe(table, hide_index=True, width="stretch")
        d1, d2 = st.columns(2)
        d1.download_button("Download CSV", table.to_csv(index=False), f"study_{chosen}.csv", "text/csv")
        d2.download_button("Download JSON", json.dumps(storage.study_results(chosen), indent=2),
                           f"study_{chosen}.json", "application/json")
        st.info("Synthetic feedback supports real-user research; it does not replace it.")

with users_tab:
    people = storage.list_personas()
    if not people:
        st.info("Synthetic users appear here after your first study.")
    else:
        st.dataframe(pd.DataFrame(people).drop(columns="id"), hide_index=True, width="stretch")
        by_id = {p["id"]: p for p in people}
        who = st.selectbox("Show memory for", list(by_id),
                           format_func=lambda i: f"{by_id[i]['name']} · {by_id[i]['segment']} · {i}")
        for m in storage.recall(who, limit=10):
            st.write(f"- **{m['feature']}** ({m['rating']}/5): {m['comment']}")
