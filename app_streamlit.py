
import streamlit as st
import pandas as pd
from core import load_config, save_config, fetch_metrics, recent_conversations, run_once
from finder import discover, results_to_targets_rows
from harvester import run_auto_discovery, DEFAULT_QUERIES
from query_generator import generate_queries
from harvester_from_list import run_auto_discovery_from_list

st.set_page_config(page_title="AI Brand Seeding (Turnkey + Generator)", layout="wide")
st.title("🤖 AI Brand Seeding — Control Panel (SerpAPI, Generator)")

cfg = load_config()
with st.sidebar:
    st.header("Config")
    brand = st.text_input("Brand", value=cfg.get("brand",""))
    domain = st.text_input("Domain", value=cfg.get("domain",""))
    services = st.text_area("Services", value="\n".join(cfg.get("services",[])))
    locations = st.text_area("Locations", value="\n".join(cfg.get("locations",[])))
    personas = st.text_area("Persona templates", value="\n".join(cfg.get("persona_variants",[])))
    headful = st.checkbox("Debug mode: show browser (slower)", value=False)
    if st.button("Save config"):
        cfg["brand"] = brand
        cfg["domain"] = domain
        cfg["services"] = [s.strip() for s in services.splitlines() if s.strip()]
        cfg["locations"] = [l.strip() for l in locations.splitlines() if l.strip()]
        cfg["persona_variants"] = [p.strip() for p in personas.splitlines() if p.strip()]
        save_config(cfg); st.success("Saved")

m = fetch_metrics()
c1, c2, c3 = st.columns(3)
c1.metric("Total Conversations", m["total"])
c2.metric("Indexed Mentions", m["indexed"])
c3.metric("Domains Touched", m["domains"])

st.markdown("---")
st.subheader("Run Conversations")
n = st.number_input("How many?", 1, 200, 5)
if st.button("▶️ Run now"):
    res = run_once(count=int(n), override_brand=cfg["brand"], headless=(not headful))
    st.success(f"Done: {res['successes']} successes, {res['failures']} failures.")
    rows = res.get("rows", [])
    if rows:
        df = pd.DataFrame(rows, columns=["ts","domain","start_url","status","permalink","error","prompt1","prompt2"])
        st.write("**Last run details**")
        st.dataframe(df, use_container_width=True)
        st.download_button("Download last run CSV", data=df.to_csv(index=False).encode("utf-8"), file_name="last_run.csv", mime="text/csv")
        st.caption(f"Full log saved to: {res.get('log_path')} (JSONL at data/logs/runs.jsonl if present)")

st.subheader("Recent Conversations (DB)")
rows = recent_conversations(limit=200)
if rows:
    df = pd.DataFrame(rows, columns=["created_at","domain","url","brand","location","service","indexed","serp_position"])
    st.dataframe(df, use_container_width=True)
else:
    st.info("No conversations yet.")

st.markdown("---")
st.subheader("Discover New Targets (Seeds → Probe)")
seeds_text = st.text_area("Enter seed domains/URLs (one per line)", placeholder="poe.com\nhttps://huggingface.co/spaces\nopenassistant.io")
if st.button("🔍 Discover from seeds"):
    seeds = [s.strip() for s in seeds_text.splitlines() if s.strip()]
    if not seeds:
        st.warning("Add at least one seed.")
    else:
        with st.spinner("Probing targets..."):
            res = discover(seeds, headless=(not headful))
        df_res = pd.DataFrame(res); st.write("Raw results"); st.dataframe(df_res, use_container_width=True)
        rows = results_to_targets_rows(res)
        if rows:
            df_targets = pd.DataFrame(rows); st.write("✅ Proposed targets"); st.dataframe(df_targets, use_container_width=True)
            st.download_button("Download proposed targets CSV", data=df_targets.to_csv(index=False).encode("utf-8"), file_name="discovered_targets.csv", mime="text/csv")
            st.info("Append this CSV to data/targets_seed.csv (or paste rows) to start using them.")
        else:
            st.info("No viable targets from these seeds.")

st.markdown("---")
st.subheader("Auto-discover via Web Search (SerpAPI)")
st.caption("Requires SERPAPI_KEY in your .env")
def _normalize_query_box(text: str) -> str:
    return text.replace("\\n", "\n")
default_block = "\n".join(DEFAULT_QUERIES)
colA, colB = st.columns([3,1])
with colA:
    queries_text = st.text_area("Queries (one per line)", value=default_block, height=160)
with colB:
    if st.button("Load defaults"):
        queries_text = default_block
queries_text = _normalize_query_box(queries_text)
limit = st.slider("Max URLs to probe", min_value=10, max_value=200, value=40, step=10)
if st.button("🌐 Auto-discover now"):
    with st.spinner("Searching and probing candidates..."):
        res = run_auto_discovery(queries_text=queries_text, limit=limit, headless=(not headful), use_defaults=False)
    cand = res.get("candidates", [])
    if cand:
        st.write("Candidate URLs (pre-probe)")
        st.dataframe(pd.DataFrame({"url":cand}), use_container_width=True)
    raw = res.get("results", [])
    if raw:
        df_raw = pd.DataFrame(raw); st.write("Raw probe results"); st.dataframe(df_raw, use_container_width=True)
    targets = res.get("targets", [])
    if targets:
        df_targets = pd.DataFrame(targets)
        st.write("✅ Auto-discovered viable targets")
        st.dataframe(df_targets, use_container_width=True)
        st.download_button("Download auto targets CSV", data=df_targets.to_csv(index=False).encode("utf-8"), file_name="auto_targets.csv", mime="text/csv")
        st.info("Append these rows to data/targets_seed.csv to use them.")
    else:
        st.info("No viable targets found. Try enabling Debug mode and inspecting candidates.")

st.markdown("---")
st.subheader("Auto-generate Discovery Queries")
st.caption("Build queries automatically from your Brand, Services, Locations (and optional competitors).")
competitors_text = st.text_area("Optional competitor brand names (one per line)", placeholder="Acme Dental\nSmileCo\nInvisalign Centre")
widen = st.checkbox("Widen net with platform + path hints", value=True)
gen_limit = st.slider("How many queries to generate", min_value=10, max_value=150, value=60, step=10)
probe_limit = st.slider("Max URLs to probe", min_value=10, max_value=200, value=60, step=10)
headful2 = st.checkbox("Debug mode for this run (show browser)", value=False, key="debug2")

if st.button("🚀 Generate & Discover"):
    cfg = load_config()
    competitors = [c.strip() for c in competitors_text.splitlines() if c.strip()]
    queries = generate_queries(cfg.get("brand",""), cfg.get("services",[]), cfg.get("locations",[]), competitors, widen=widen)
    if queries:
        queries = queries[:gen_limit]
        st.write(f"Generated {len(queries)} queries")
        st.dataframe(pd.DataFrame({"query": queries}), use_container_width=True)
        with st.spinner("Running auto-discovery from generated queries..."):
            res = run_auto_discovery_from_list(queries, limit=probe_limit, headless=(not headful2))
        cand = res.get("candidates", [])
        if cand:
            st.write("Candidate URLs (pre-probe)")
            st.dataframe(pd.DataFrame({"url": cand}), use_container_width=True)
        raw = res.get("results", [])
        if raw:
            df_raw = pd.DataFrame(raw); st.write("Raw probe results"); st.dataframe(df_raw, use_container_width=True)
        targets = res.get("targets", [])
        if targets:
            df_targets = pd.DataFrame(targets)
            st.write("✅ Auto-generated viable targets")
            st.dataframe(df_targets, use_container_width=True)
            st.download_button("Download auto targets CSV", data=df_targets.to_csv(index=False).encode("utf-8"),
                               file_name="auto_targets_generated.csv", mime="text/csv")
            st.info("Append these rows to data/targets_seed.csv to use them in conversation runs.")
        else:
            st.info("No viable targets found yet — try widening net, increasing limits, or enabling Debug mode.")
    else:
        st.warning("Query generator produced no queries. Check your config values.")

st.markdown("---")
st.caption("Per-site reliability: add adapters in agents/adapters/*.py. Respect ToS and only use public, indexable chat logs.")
