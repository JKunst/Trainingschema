import streamlit as st
from datetime import date, timedelta

from db import init_db, get_week_data, upsert_training_day
from calculations import calculate_day_blocks, pace_float_to_str, pace_str_to_float

st.set_page_config(layout="wide")
st.title("🏃 Trainingsschema")

init_db()

# ---------------- CSS ----------------
st.markdown("""
<style>
.training-card {
    border: 1px solid #e6e6e6;
    border-radius: 12px;
    padding: 12px;
    height: 230px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    background-color: #fafafa;
    width: 100%;
    box-sizing: border-box;
}
.training-title {
    font-weight: 600;
    margin-bottom: 6px;
}
.training-empty {
    color: #999;
    font-style: italic;
}
</style>
""", unsafe_allow_html=True)

# gebruik small gap



# ---------------- WEEK SELECT ----------------

week_start = st.date_input("📅 Start van de week", date.today())
year, week, _ = week_start.isocalendar()

rows = get_week_data(week, year)
rows_by_date = {r["date"]: r for r in rows}

# ---------------- WEEK VIEW ----------------


week_km = 0
with st.container():
    cols = st.columns(7, gap="small")
for i, col in enumerate(cols):
    day = week_start + timedelta(days=i)
    day_key = day.isoformat()

    with col:
        if day_key in rows_by_date:
            r = rows_by_date[day_key]
            blocks = calculate_day_blocks(r)
            week_km += blocks["total"]
            rest_pace_display = (
                pace_float_to_str(r["rest_pace"]) + "/km"
                if r["rest_pace"] and r["rest_type"] == "min"
                else ""
            )
            st.markdown(f"""
            <div class="training-card">
                <div>
                    <div class="training-title">{day.strftime('%a %d-%m')}</div>

                    WU: {r['wu_value']} {r['wu_type']} 
                    @ {pace_float_to_str(r['wu_pace'])}/km → {blocks['wu']:.2f} km<br>

                    Series: {r['series_count']}× {r['work_value']}{r['work_type']} 
                    @ {pace_float_to_str(r['work_pace'])}/km → {blocks['work']:.2f} km per serie<br>

                    Rust: {r['rest_value']}{r['rest_type']} 
                    @ {pace_float_to_str(r['rest_pace'])}/km → {blocks['rest']:.2f} km per serie<br>

                    CD: {int(r['cd_value'])} km → {blocks['cd']:.2f} km
                </div>
                <div>📏 Totaal: {blocks['total']:.2f} km</div>
            </div>
            """, unsafe_allow_html=True)

        else:
            st.markdown(f"""
            <div class="training-card">
                <div>
                    <div class="training-title">{day.strftime('%a %d-%m')}</div>
                    <div class="training-empty">Geen training</div>
                </div>
            </div>
            """, unsafe_allow_html=True)

        if st.button("✏️ Bewerken", key=day_key):
            st.session_state.edit_day = day_key

# ---------------- SIDEBAR EDIT ----------------

if "edit_day" in st.session_state:
    d = st.session_state.edit_day
    existing = rows_by_date.get(d)

    st.sidebar.header(f"✏️ Training – {d}")

    # Defaults
    wu_type = st.sidebar.selectbox(
        "WU type", ["km", "min"],
        index=0 if not existing or existing["wu_type"] == "km" else 1
    )
    wu_value = st.sidebar.number_input(
        "WU hoeveelheid", 0.0,
        value=existing["wu_value"] if existing else 0.0
    )
    wu_pace_str = st.sidebar.text_input(
        "WU tempo (m:ss)",
        value=pace_float_to_str(existing["wu_pace"]) if existing else "5:30"
    )
    wu_pace = pace_str_to_float(wu_pace_str)

    st.sidebar.subheader("🏃 Hoofdprogramma")

    series_count = st.sidebar.number_input(
        "Aantal series", 1, 30,
        value=existing["series_count"] if existing else 6
    )

    work_type = st.sidebar.selectbox(
        "Serie type", ["m", "min"],
        index=0 if not existing or existing["work_type"] == "m" else 1
    )
    work_value = st.sidebar.number_input(
        "Serie inhoud", 0.0,
        value=existing["work_value"] if existing else 0.0
    )
    work_pace_str = st.sidebar.text_input(
        "Serie tempo (m:ss)",
        value=pace_float_to_str(existing["work_pace"]) if existing else "4:00"
    )
    work_pace = pace_str_to_float(work_pace_str)

    rest_type = st.sidebar.selectbox(
        "Rust type", ["m", "min"],
        index=0 if not existing or existing["rest_type"] == "m" else 1
    )
    rest_value = st.sidebar.number_input(
        "Rust", 0.0,
        value=existing["rest_value"] if existing else 0.0
    )
    rest_pace_str = st.sidebar.text_input(
        "Rest tempo (m:ss)",
        value=pace_float_to_str(existing["rest_pace"]) if existing else "4:00"
    )
    rest_pace = pace_str_to_float(rest_pace_str)

    st.sidebar.subheader("❄️ Cool-down")

    cd_value = st.sidebar.number_input(
        "Cool-down (km)", 0.0,
        value=existing["cd_value"] if existing else 3.0
    )


    if st.sidebar.button("💾 Opslaan"):
        upsert_training_day((
            d, week, year,
            wu_type, wu_value, wu_pace,
            series_count, work_type, work_value, work_pace,
            rest_type, rest_value, rest_pace,
            cd_value
        ))
        del st.session_state.edit_day
        st.rerun()

# ---------------- WEEK TOTAL ----------------

st.divider()
st.metric("📏 Verwachte kilometers deze week", f"{week_km:.1f} km")
