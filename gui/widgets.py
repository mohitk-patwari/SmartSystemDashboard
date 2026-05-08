import streamlit as st


def colored_badge(value, thresholds=(70, 85)):
    """Return a color hex for value based on thresholds: (yellow_threshold, red_threshold)"""
    try:
        v = float(value)
    except Exception:
        return "gray"
    yellow, red = thresholds
    if v >= red:
        return "#ff4d4d"
    if v >= yellow:
        return "#ffd24d"
    return "#4dff88"


def progress_with_label(label, value, thresholds=(70, 85)):
    color = colored_badge(value, thresholds)
    st.markdown(f"**{label}**")
    st.progress(min(max(int(value), 0), 100))
    st.markdown(f"<div style='background:{color};width:100%;height:8px;border-radius:4px;margin-top:6px'></div>", unsafe_allow_html=True)
