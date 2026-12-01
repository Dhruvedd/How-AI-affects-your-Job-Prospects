"""How AI Affects Your Job Prospects - Streamlit app.

Pick a college major, press Submit, and see how layoffs in the industries
that major feeds into have played out since ChatGPT launched (Nov 30, 2022).
"""

import os

import altair as alt
import pandas as pd
import streamlit as st

from data_loader import get_data_dir, load_layoffs, load_us_labor
from majors import FRED_LABELS, MAJOR_TO_INDUSTRIES

CHATGPT_LAUNCH = pd.Timestamp("2022-11-30")
AI_COLOR = "#f47230"     # categorical slot 2 (orange): AI / data-focused companies
OTHER_COLOR = "#257de0"  # categorical slot 1 (blue): all other companies
MIN_EVENTS = 30          # below this, flag the result as a small sample

st.set_page_config(page_title="How AI Affects Your Job Prospects", page_icon="🎓", layout="centered")


def _secrets_to_env() -> None:
    """On Streamlit Cloud, copy Kaggle secrets into environment variables."""
    try:
        for key in ("KAGGLE_USERNAME", "KAGGLE_KEY"):
            if key in st.secrets and not os.getenv(key):
                os.environ[key] = str(st.secrets[key])
    except Exception:
        pass  # no secrets.toml locally - .env / real env vars are used instead


@st.cache_data(ttl=60 * 60 * 24, show_spinner="Loading the latest layoff data…")
def load_all():
    _secrets_to_env()
    data_dir, source = get_data_dir()
    return load_layoffs(data_dir), load_us_labor(data_dir), source


def fmt(n: float) -> str:
    return f"{n:,.0f}"


layoffs, labor, data_source = load_all()

st.title("🎓 How AI affects your job prospects")
st.write(
    "Choose your college major to see how layoffs have hit the industries that "
    "typically hire people with your degree since **ChatGPT launched on Nov 30, 2022**."
)

with st.form("major_form"):
    major = st.selectbox("Your college major", sorted(MAJOR_TO_INDUSTRIES), index=None,
                         placeholder="Select your major…")
    submitted = st.form_submit_button("Submit", type="primary")

if submitted and not major:
    st.warning("Please choose a major first.")

if submitted and major:
    cfg = MAJOR_TO_INDUSTRIES[major]
    industries = cfg["industries"]

    post = layoffs[layoffs["date"] >= CHATGPT_LAUNCH]
    field = post[post["industry"].isin(industries)]
    field_people = field["layoff_count"].sum()
    ai_people = field.loc[field["is_ai_company"], "layoff_count"].sum()
    ai_share_field = 100 * ai_people / field_people if field_people else 0
    ai_share_all = 100 * post.loc[post["is_ai_company"], "layoff_count"].sum() / post["layoff_count"].sum()
    field_share_of_all = 100 * field_people / post["layoff_count"].sum()

    # ---- Headline statistic -------------------------------------------------
    st.subheader(f"Your result: {major}")
    if field.empty:
        st.info("The dataset has no layoff events for this major's industries since Nov 2022.")
        st.stop()

    comparison = "higher than" if ai_share_field > ai_share_all else "lower than"
    st.markdown(
        f"""
        <div style="padding:1.2rem 1.4rem;border-radius:12px;border:1px solid rgba(128,128,128,.3);margin-bottom:1rem">
          <div style="font-size:3rem;font-weight:700;line-height:1">{ai_share_field:.1f}%</div>
          <div style="font-size:1.05rem;margin-top:.5rem">
            of the <b>{fmt(field_people)}</b> tracked layoffs in {major} industries since ChatGPT launched
            came from <b>AI / data-focused companies</b>, {comparison} the
            <b>{ai_share_all:.1f}%</b> average across all industries.
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    c1, c2, c3 = st.columns(3)
    c1.metric("People laid off", fmt(field_people))
    c2.metric("Layoff events", fmt(len(field)))
    c3.metric("Share of all tracked layoffs", f"{field_share_of_all:.1f}%")
    st.caption("Industries counted for this major: " + ", ".join(industries))

    if len(field) < MIN_EVENTS:
        st.warning(f"Small sample: only {len(field)} layoff events match these industries, "
                   "so treat this number with caution.")

    # ---- Chart: layoffs per quarter, AI-focused vs other --------------------
    st.markdown("#### Layoffs per quarter in your field's industries")
    hist = layoffs[layoffs["industry"].isin(industries)].copy()
    hist["quarter"] = hist["date"].dt.to_period("Q").dt.start_time
    hist["Company type"] = hist["is_ai_company"].map({True: "AI / data-focused", False: "Other companies"})
    q = hist.groupby(["quarter", "Company type"], as_index=False)["layoff_count"].sum()

    bars = (
        alt.Chart(q)
        .mark_bar(cornerRadiusTopLeft=3, cornerRadiusTopRight=3, width={"band": 0.8})
        .encode(
            x=alt.X("yearquarter(quarter):T", title=None, axis=alt.Axis(format="%Y", tickCount="year", grid=False)),
            y=alt.Y("layoff_count:Q", title="People laid off", stack=True,
                    axis=alt.Axis(gridOpacity=0.3)),
            color=alt.Color("Company type:N",
                            scale=alt.Scale(domain=["Other companies", "AI / data-focused"],
                                            range=[OTHER_COLOR, AI_COLOR]),
                            legend=alt.Legend(orient="top", title=None)),
            order=alt.Order("Company type:N", sort="descending"),
            tooltip=[alt.Tooltip("quarter:T", title="Quarter", format="%b %Y"),
                     "Company type:N",
                     alt.Tooltip("layoff_count:Q", title="People laid off", format=",")],
        )
    )
    rule = alt.Chart(pd.DataFrame({"d": [CHATGPT_LAUNCH]})).mark_rule(strokeDash=[4, 4], color="gray").encode(x="d:T")
    label = alt.Chart(pd.DataFrame({"d": [CHATGPT_LAUNCH], "t": ["ChatGPT launch"]})).mark_text(
        align="left", dx=4, dy=-6, color="gray").encode(x="d:T", y=alt.value(0), text="t:N")
    st.altair_chart((bars + rule + label).properties(height=320), width="stretch")

    st.markdown("#### Biggest layoffs in your field since ChatGPT launched")
    top = (field.groupby(["company", "industry", "is_ai_company"], as_index=False)["layoff_count"].sum()
           .nlargest(5, "layoff_count"))
    top["AI / data-focused?"] = top["is_ai_company"].map({True: "Yes", False: "No"})
    top = top.rename(columns={"company": "Company", "industry": "Industry", "layoff_count": "People laid off"})
    st.dataframe(top[["Company", "Industry", "AI / data-focused?", "People laid off"]].astype({"People laid off": int}),
                 hide_index=True, width="stretch",
                 column_config={"People laid off": st.column_config.NumberColumn(format="localized")})

    with st.expander("See the data behind this chart"):
        table = q.pivot(index="quarter", columns="Company type", values="layoff_count").fillna(0)
        table.index = table.index.to_period("Q").astype(str)
        st.dataframe(table.astype(int), width="stretch")

    # ---- Optional: US employment trend for the related sector ---------------
    series = cfg.get("fred_series")
    if series:
        s = labor[["date", series]].dropna()
        before = s[s["date"] <= CHATGPT_LAUNCH].iloc[-1]
        latest = s.iloc[-1]
        change = 100 * (latest[series] - before[series]) / before[series]
        st.markdown(f"#### {FRED_LABELS[series]}")
        st.metric(f"Change since Nov 2022 (to {latest['date']:%b %Y})",
                  f"{latest[series]:,.0f}k jobs", f"{change:+.1f}%")
        line = (
            alt.Chart(s)
            .mark_line(strokeWidth=2, color=OTHER_COLOR)
            .encode(x=alt.X("date:T", title=None, axis=alt.Axis(grid=False)),
                    y=alt.Y(f"{series}:Q", title="Employees (thousands)", scale=alt.Scale(zero=False),
                            axis=alt.Axis(gridOpacity=0.3)),
                    tooltip=[alt.Tooltip("date:T", title="Month", format="%b %Y"),
                             alt.Tooltip(f"{series}:Q", title="Thousands", format=",")])
        )
        st.altair_chart((line + rule).properties(height=240), width="stretch")

    # ---- Caveats --------------------------------------------------------------
    with st.expander("How to read this (important caveats)"):
        st.markdown(
            """
- **"AI / data-focused company" is not the same as "laid off because of AI."** The dataset flags
  companies whose business is AI, ML, data, security or crypto (including Big Tech firms such as Amazon,
  Google, Meta, Microsoft and Intel); it does not record why a layoff happened.
- **Majors are linked to industries by hand** (see `majors.py`). Your actual job prospects depend on
  your role, location and skills, not just the industry.
- Layoff events come mostly from **tech and startup companies tracked by layoffs.fyi**, so traditional
  employers (hospitals, schools, government) are under-represented.
- About 60% of events are US-based; the rest are global.
            """
        )

st.divider()
st.caption(
    f"Data: [Global AI Layoffs & Job Market (2020-Present)]"
    f"(https://www.kaggle.com/datasets/belbino/global-ai-layoffs-and-job-market-2020-present) "
    f"by belbino on Kaggle (CC0), loaded from the {data_source}. "
    f"Layoff data runs from {layoffs['date'].min():%b %Y} to {layoffs['date'].max():%b %Y}."
)
