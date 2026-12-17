import streamlit as st
import pandas as pd
import random
import plotly.express as px

from datetime import datetime


# ==========================================
# INTERNAL CONFIGURATION
# ==========================================

SMOKE_THRESHOLD = 250

MAX_HISTORY = 100


# ==========================================
# LIVE ENVIRONMENTAL SENSOR MONITORING
# ==========================================

def display_phase31():

    st.divider()

    st.header("Live Environmental Sensor Monitoring")

    st.markdown(

        "Monitor simulated forest environmental conditions "
        "through sensor readings, historical charts "
        "and automatic smoke detection warnings."

    )

    st.info("Environmental Sensor Simulation Mode")

    # ==========================================
    # INITIALIZE SENSOR HISTORY
    # ==========================================

    if "phase31_data" not in st.session_state:

        st.session_state.phase31_data = pd.DataFrame(

            columns=[

                "Time",

                "Temperature",

                "Humidity",

                "Smoke",

                "Vegetation"

            ]

        )

    # ==========================================
    # GENERATE SENSOR READINGS
    # ==========================================

    if st.button(

        "Generate Live Sensor Reading",

        key="phase31_generate"

    ):

        new_reading = {

            "Time": datetime.now().strftime("%H:%M:%S"),

            "Temperature": round(
                random.uniform(25, 45), 2
            ),

            "Humidity": round(
                random.uniform(20, 80), 2
            ),

            "Smoke": round(
                random.uniform(0, 500), 2
            ),

            "Vegetation": round(
                random.uniform(10, 100), 2
            )

        }

        new_row = pd.DataFrame([new_reading])

        existing_data = st.session_state.phase31_data

        if existing_data.empty:

            st.session_state.phase31_data = new_row

        else:

            st.session_state.phase31_data = pd.concat(

                [existing_data, new_row],

                ignore_index=True

            ).tail(MAX_HISTORY).reset_index(drop=True)

    data = st.session_state.phase31_data.copy()

    # ==========================================
    # CHECK SENSOR DATA AVAILABILITY
    # ==========================================

    if data.empty:

        st.info(

            "Click Generate Live Sensor Reading "
            "to begin environmental monitoring."

        )

        return

    # ==========================================
    # INTERNAL SMOKE DETECTION
    # ==========================================

    data["Smoke Detection"] = data["Smoke"].apply(

        lambda value:

        "SMOKE DETECTED"

        if float(value) >= SMOKE_THRESHOLD

        else "NO SMOKE"

    )

    latest = data.iloc[-1]

    smoke_detected = (

        latest["Smoke Detection"] == "SMOKE DETECTED"

    )

    # ==========================================
    # LATEST SENSOR READINGS
    # ==========================================

    st.subheader("Latest Environmental Sensor Readings")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(

        "Temperature",

        f"{latest['Temperature']:.1f} °C"

    )

    col2.metric(

        "Humidity",

        f"{latest['Humidity']:.1f}%"

    )

    col3.metric(

        "Smoke Detection",

        latest["Smoke Detection"]

    )

    col4.metric(

        "Vegetation Density",

        f"{latest['Vegetation']:.1f}%"

    )

    st.caption(

        f"Last Sensor Reading: {latest['Time']}"

    )

    # ==========================================
    # AUTOMATIC SMOKE WARNING
    # ==========================================

    st.subheader("Smoke Detection & Early Warning")

    if smoke_detected:

        st.error(

            "SMOKE DETECTED! "
            "Immediate sensor location verification required."

        )

    else:

        st.success("No smoke detected.")

    # ==========================================
    # SENSOR MONITORING SUMMARY
    # ==========================================

    smoke_events = int(

        (data["Smoke Detection"] == "SMOKE DETECTED").sum()

    )

    no_smoke_events = int(

        (data["Smoke Detection"] == "NO SMOKE").sum()

    )

    col1, col2, col3 = st.columns(3)

    col1.metric(

        "Total Recorded Readings",

        len(data)

    )

    col2.metric(

        "Smoke Detected Readings",

        smoke_events

    )

    col3.metric(

        "No Smoke Readings",

        no_smoke_events

    )

    # ==========================================
    # TEMPERATURE MONITORING
    # ==========================================

    st.subheader("Temperature Monitoring")

    fig_temperature = px.line(

        data,

        x="Time",

        y="Temperature",

        markers=True,

        labels={

            "Temperature": "Temperature (°C)",

            "Time": "Reading Time"

        }

    )

    fig_temperature.update_traces(

        line_color="orange"

    )

    st.plotly_chart(

        fig_temperature,

        width="stretch"

    )

    # ==========================================
    # HUMIDITY MONITORING
    # ==========================================

    st.subheader("Humidity Monitoring")

    fig_humidity = px.line(

        data,

        x="Time",

        y="Humidity",

        markers=True,

        labels={

            "Humidity": "Humidity (%)",

            "Time": "Reading Time"

        }

    )

    fig_humidity.update_traces(

        line_color="blue"

    )

    fig_humidity.update_yaxes(

        range=[0, 100]

    )

    st.plotly_chart(

        fig_humidity,

        width="stretch"

    )

    # ==========================================
    # BINARY SMOKE DETECTION HISTORY
    # ==========================================

    st.subheader("Smoke Detection History")

    fig_smoke = px.scatter(

        data,

        x="Time",

        y="Smoke Detection",

        color="Smoke Detection",

        color_discrete_map={

            "SMOKE DETECTED": "red",

            "NO SMOKE": "green"

        },

        category_orders={

            "Smoke Detection": [

                "NO SMOKE",

                "SMOKE DETECTED"

            ]

        },

        labels={

            "Time": "Reading Time",

            "Smoke Detection": "Detection Status"

        }

    )

    fig_smoke.update_traces(

        marker=dict(size=12)

    )

    fig_smoke.update_layout(

        showlegend=False,

        height=300

    )

    st.plotly_chart(

        fig_smoke,

        width="stretch"

    )

    # ==========================================
    # VEGETATION MONITORING
    # ==========================================

    st.subheader("Vegetation Density Monitoring")

    fig_vegetation = px.line(

        data,

        x="Time",

        y="Vegetation",

        markers=True,

        labels={

            "Vegetation": "Vegetation Density (%)",

            "Time": "Reading Time"

        }

    )

    fig_vegetation.update_traces(

        line_color="green"

    )

    fig_vegetation.update_yaxes(

        range=[0, 100]

    )

    st.plotly_chart(

        fig_vegetation,

        width="stretch"

    )

    # ==========================================
    # SENSOR MONITORING HISTORY
    # ==========================================

    st.subheader("Environmental Sensor History")

    # Numerical smoke readings remain internal
    display_data = data[

        [

            "Time",

            "Temperature",

            "Humidity",

            "Smoke Detection",

            "Vegetation"

        ]

    ].copy()

    display_data = display_data.rename(columns={

        "Temperature": "Temperature (°C)",

        "Humidity": "Humidity (%)",

        "Vegetation": "Vegetation Density (%)"

    })

    st.dataframe(

        display_data,

        width="stretch",

        hide_index=True

    )

    # ==========================================
    # DOWNLOAD SENSOR REPORT
    # ==========================================

    st.download_button(

        label="Download Environmental Sensor Report",

        data=display_data.to_csv(index=False),

        file_name="environmental_sensor_history.csv",

        mime="text/csv",

        key="phase31_download"

    )

    # ==========================================
    # SYSTEM INFORMATION
    # ==========================================

    st.caption(

        "Academic prototype: Environmental sensor readings "
        "are randomly generated for demonstration. "
        "Smoke readings are processed internally. "
        "This module does not receive physical sensor data "
        "or verify LoRa communication."

    )