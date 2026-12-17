import streamlit as st
import pandas as pd
import plotly.express as px


# ==========================================
# INTERNAL SMOKE CONFIGURATION
# ==========================================

SMOKE_THRESHOLD = 250


# ==========================================
# REAL-TIME MQTT SENSOR VISUALIZATION
# ==========================================

def display_phase32():

    st.divider()

    st.header("Real-Time MQTT Sensor Visualization")

    st.write(
        "Visualize incoming environmental sensor data "
        "directly from the MQTT receiver."
    )

    # ==========================================
    # ACCESS MQTT RECEIVER
    # ==========================================

    if "phase28_receiver" not in st.session_state:

        st.warning(
            "Please initialize the MQTT Receiver first."
        )

        return

    receiver = st.session_state.phase28_receiver

    # Safely retrieve MQTT history
    with receiver.lock:

        history = list(receiver.history)

        connected = receiver.connected

    # ==========================================
    # MQTT CONNECTION STATUS
    # ==========================================

    if connected:

        st.success("MQTT Receiver Connected")

    else:

        st.warning(
            "MQTT Receiver Disconnected. "
            "Displayed sensor readings may be outdated."
        )

    if not history:

        st.info(
            "Waiting for sensor data. Connect the MQTT "
            "receiver and start the sensor publisher."
        )

        return

    # ==========================================
    # PREPARE SENSOR DATA
    # ==========================================

    df = pd.DataFrame(history)

    required_columns = [

        "Timestamp",

        "Temperature",

        "Humidity",

        "Smoke",

        "Vegetation",

        "Fire Risk",

        "Risk Level"

    ]

    if not all(
        column in df.columns
        for column in required_columns
    ):

        st.error("Incomplete MQTT sensor data.")

        return

    # ==========================================
    # INTERNAL SMOKE DETECTION
    # ==========================================

    smoke_values = pd.to_numeric(
        df["Smoke"],
        errors="coerce"
    )

    df["Smoke Detection"] = smoke_values.apply(

        lambda value:

        "UNKNOWN"

        if pd.isna(value)

        else (

            "SMOKE DETECTED"

            if value >= SMOKE_THRESHOLD

            else "NO SMOKE"

        )

    )

    latest = df.iloc[-1]

    smoke_detected = (

        latest["Smoke Detection"] == "SMOKE DETECTED"

    )

    # ==========================================
    # LATEST LIVE SENSOR READINGS
    # ==========================================

    st.subheader("Latest Live Sensor Readings")

    col1, col2 = st.columns(2)

    col1.metric(

        "Temperature",

        f"{latest['Temperature']:.1f} °C"

    )

    col2.metric(

        "Humidity",

        f"{latest['Humidity']:.1f}%"

    )

    col3, col4 = st.columns(2)

    col3.metric(

        "Smoke Detection",

        latest["Smoke Detection"]

    )

    col4.metric(

        "Vegetation Density",

        f"{latest['Vegetation']:.1f}%"

    )

    st.caption(

        f"Last Received Reading: {latest['Timestamp']}"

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

    elif latest["Smoke Detection"] == "UNKNOWN":

        st.warning(

            "Smoke sensor reading is unavailable or invalid."

        )

    else:

        st.success(

            "No smoke detected in the latest reading."

        )

    # ==========================================
    # SENSOR MONITORING STATISTICS
    # ==========================================

    smoke_events = int(

        (df["Smoke Detection"] == "SMOKE DETECTED").sum()

    )

    no_smoke_events = int(

        (df["Smoke Detection"] == "NO SMOKE").sum()

    )

    col1, col2, col3 = st.columns(3)

    col1.metric(

        "Stored MQTT Readings",

        len(df)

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
    # TEMPERATURE TREND
    # ==========================================

    st.subheader("Temperature Trend")

    fig_temp = px.line(

        df,

        x="Timestamp",

        y="Temperature",

        markers=True,

        title="Live Temperature (°C)"

    )

    fig_temp.update_traces(

        line_color="orange"

    )

    st.plotly_chart(

        fig_temp,

        width="stretch",

        key="phase32_temperature"

    )

    # ==========================================
    # HUMIDITY TREND
    # ==========================================

    st.subheader("Humidity Trend")

    fig_humidity = px.line(

        df,

        x="Timestamp",

        y="Humidity",

        markers=True,

        title="Live Humidity (%)"

    )

    fig_humidity.update_traces(

        line_color="blue"

    )

    fig_humidity.update_yaxes(

        range=[0, 100]

    )

    st.plotly_chart(

        fig_humidity,

        width="stretch",

        key="phase32_humidity"

    )

    # ==========================================
    # BINARY SMOKE DETECTION TREND
    # ==========================================

    st.subheader("Smoke Detection Trend")

    fig_smoke = px.scatter(

        df,

        x="Timestamp",

        y="Smoke Detection",

        color="Smoke Detection",

        title="Live Smoke Detection History",

        color_discrete_map={

            "SMOKE DETECTED": "red",

            "NO SMOKE": "green",

            "UNKNOWN": "gray"

        },

        category_orders={

            "Smoke Detection": [

                "NO SMOKE",

                "SMOKE DETECTED",

                "UNKNOWN"

            ]

        }

    )

    fig_smoke.update_traces(

        marker=dict(size=10)

    )

    fig_smoke.update_layout(

        height=300,

        showlegend=False,

        xaxis_title="Received Time",

        yaxis_title="Smoke Detection Status"

    )

    st.plotly_chart(

        fig_smoke,

        width="stretch",

        key="phase32_smoke"

    )

    # ==========================================
    # VEGETATION DENSITY TREND
    # ==========================================

    st.subheader("Vegetation Density Trend")

    fig_vegetation = px.line(

        df,

        x="Timestamp",

        y="Vegetation",

        markers=True,

        title="Live Vegetation Density (%)"

    )

    fig_vegetation.update_traces(

        line_color="green"

    )

    fig_vegetation.update_yaxes(

        range=[0, 100]

    )

    st.plotly_chart(

        fig_vegetation,

        width="stretch",

        key="phase32_vegetation"

    )

    # ==========================================
    # LIVE FIRE RISK MONITORING
    # ==========================================

    st.subheader("Live Fire Risk Monitoring")

    fire_risk = float(latest["Fire Risk"])

    risk_level = str(latest["Risk Level"]).upper()

    # Independent smoke-based warning override
    if smoke_detected and risk_level in [

        "LOW",

        "MODERATE",

        "UNKNOWN"

    ]:

        risk_level = "HIGH"

    col1, col2 = st.columns(2)

    col1.metric(

        "Sensor-Based Fire Risk Score",

        f"{fire_risk:.1f}/100"

    )

    col2.metric(

        "Final Alert Level",

        risk_level

    )

    st.progress(

        max(0, min(100, int(fire_risk)))

    )

    if risk_level == "CRITICAL":

        st.error(

            "CRITICAL FIRE RISK: "
            "Immediate field verification required."

        )

    elif risk_level == "HIGH":

        st.error(

            "HIGH FIRE RISK: "
            "Inspect the affected sensor location."

        )

    elif risk_level == "MODERATE":

        st.warning(

            "MODERATE FIRE RISK: "
            "Increase environmental monitoring."

        )

    elif risk_level == "LOW":

        st.success(

            "LOW FIRE RISK: Continue regular monitoring."

        )

    else:

        st.warning("Fire risk classification unavailable.")

    # ==========================================
    # HISTORICAL FIRE RISK TREND
    # ==========================================

    fig_risk = px.line(

        df,

        x="Timestamp",

        y="Fire Risk",

        markers=True,

        title="MQTT-Based Fire Risk Trend",

        hover_data=["Risk Level"],

        labels={

            "Fire Risk": "Fire Risk Score",

            "Timestamp": "Received Time"

        }

    )

    fig_risk.update_traces(

        line_color="orange"

    )

    fig_risk.update_yaxes(

        range=[0, 100]

    )

    st.plotly_chart(

        fig_risk,

        width="stretch",

        key="phase32_risk"

    )

    # ==========================================
    # RECEIVED MQTT SENSOR HISTORY
    # ==========================================

    st.subheader("Received MQTT Data")

    # Hide numerical smoke readings
    display_df = df.drop(

        columns=["Smoke"],

        errors="ignore"

    )

    st.dataframe(

        display_df.tail(20),

        width="stretch",

        hide_index=True

    )

    # ==========================================
    # DOWNLOAD MQTT MONITORING REPORT
    # ==========================================

    st.download_button(

        label="Download Real-Time MQTT Sensor Report",

        data=display_df.to_csv(index=False),

        file_name="real_time_mqtt_sensor_report.csv",

        mime="text/csv",

        key="phase32_download"

    )

    # ==========================================
    # SYSTEM INFORMATION
    # ==========================================

    st.caption(

        "Sensor readings come from the MQTT receiver. "
        "Numerical smoke readings are processed internally. "
        "Fire risk scores are illustrative multi-sensor "
        "estimates and are not validated emergency predictions."

    )