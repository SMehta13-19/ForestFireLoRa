import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px

from datetime import datetime


# ==========================================
# INTERNAL SMOKE CONFIGURATION
# ==========================================

SMOKE_THRESHOLD = 250


# ==========================================
# IoT SENSOR MONITORING
# ==========================================

def display_phase27():

    st.divider()

    st.header("IoT Environmental Sensor Monitoring")

    st.write(
        "Simulated forest monitoring using IoT sensors, "
        "multi-sensor fusion and LoRa communication."
    )

    # Initialize sensor data
    if "phase27_sensor_data" not in st.session_state:

        st.session_state.phase27_sensor_data = {

            "Temperature": 32.0,

            "Humidity": 45.0,

            "Smoke": 80.0,

            "Leaf_Density": 55.0

        }

    # ==========================================
    # SENSOR CONTROLS
    # ==========================================

    st.subheader("IoT Environmental Sensor Simulator")

    col1, col2 = st.columns(2)

    with col1:

        temperature = st.slider(

            "Temperature (°C)",

            10.0, 60.0, 32.0,

            key="phase27_temperature"

        )

        humidity = st.slider(

            "Humidity (%)",

            0.0, 100.0, 45.0,

            key="phase27_humidity"

        )

    with col2:

        leaf_density = st.slider(

            "Vegetation Density (%)",

            0.0, 100.0, 55.0,

            key="phase27_vegetation"

        )

        # Generate smoke reading internally
        if st.button(

            "Refresh Smoke Sensor",

            key="phase27_refresh_smoke"

        ):

            st.session_state.phase27_sensor_data["Smoke"] = (
                float(np.random.uniform(0, 500))
            )

        smoke = float(

            st.session_state.phase27_sensor_data["Smoke"]

        )

        smoke_detected = smoke >= SMOKE_THRESHOLD

        smoke_status = (

            "SMOKE DETECTED"

            if smoke_detected

            else "NO SMOKE"

        )

        st.metric(

            "Smoke Detection",

            smoke_status

        )

    # Store current sensor readings internally
    st.session_state.phase27_sensor_data = {

        "Temperature": temperature,

        "Humidity": humidity,

        "Smoke": smoke,

        "Leaf_Density": leaf_density

    }

    # ==========================================
    # MULTI-SENSOR FUSION
    # ==========================================

    temperature_risk = (

        (temperature - 10) / 50

    ) * 30

    humidity_risk = (

        (100 - humidity) / 100

    ) * 25

    smoke_risk = (

        smoke / 500

    ) * 30

    vegetation_risk = (

        leaf_density / 100

    ) * 15

    fire_risk = (

        temperature_risk

        + humidity_risk

        + smoke_risk

        + vegetation_risk

    )

    fire_risk = float(

        np.clip(fire_risk, 0, 100)

    )

    # ==========================================
    # FIRE RISK CLASSIFICATION
    # ==========================================

    if fire_risk < 25:

        risk_level = "LOW"

    elif fire_risk < 50:

        risk_level = "MODERATE"

    elif fire_risk < 75:

        risk_level = "HIGH"

    else:

        risk_level = "CRITICAL"

    # Independent smoke-based alert override
    if smoke_detected and risk_level in [

        "LOW",

        "MODERATE"

    ]:

        risk_level = "HIGH"

    # ==========================================
    # SENSOR DASHBOARD
    # ==========================================

    st.subheader("Environmental Sensor Dashboard")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(

        "Temperature",

        f"{temperature:.1f} °C"

    )

    col2.metric(

        "Humidity",

        f"{humidity:.1f}%"

    )

    col3.metric(

        "Smoke Detection",

        smoke_status

    )

    col4.metric(

        "Vegetation Density",

        f"{leaf_density:.1f}%"

    )

    # ==========================================
    # FIRE RISK ASSESSMENT
    # ==========================================

    st.subheader("Multi-Sensor Fire Risk Assessment")

    col1, col2 = st.columns(2)

    col1.metric(

        "Sensor-Based Risk Score",

        f"{fire_risk:.1f}/100"

    )

    col2.metric(

        "Final Alert Level",

        risk_level

    )

    st.progress(int(fire_risk))

    # ==========================================
    # AUTOMATIC SMOKE WARNING
    # ==========================================

    st.subheader("IoT Early Warning System")

    if smoke_detected:

        st.error(

            "SMOKE DETECTED! "
            "Immediate sensor location verification required."

        )

    else:

        st.success("No smoke detected.")

    # ==========================================
    # FIRE RISK WARNING
    # ==========================================

    if risk_level == "LOW":

        st.success(

            "LOW RISK: Continue regular forest monitoring."

        )

    elif risk_level == "MODERATE":

        st.warning(

            "MODERATE RISK: Increase monitoring frequency."

        )

    elif risk_level == "HIGH":

        st.error(

            "HIGH RISK: Investigate the sensor location "
            "and notify forest monitoring personnel."

        )

    else:

        st.error(

            "CRITICAL RISK: Immediate field verification "
            "and emergency preparedness are recommended."

        )

    # ==========================================
    # SENSOR CONTRIBUTION VISUALIZATION
    # ==========================================

    st.subheader("Environmental Sensor Risk Analysis")

    # Numerical smoke contribution remains internal
    risk_df = pd.DataFrame({

        "Sensor": [

            "Temperature",

            "Humidity",

            "Vegetation"

        ],

        "Risk Contribution": [

            temperature_risk,

            humidity_risk,

            vegetation_risk

        ]

    })

    fig = px.bar(

        risk_df,

        x="Sensor",

        y="Risk Contribution",

        color="Sensor",

        title="Environmental Sensor Risk Contributions",

        color_discrete_map={

            "Temperature": "orange",

            "Humidity": "blue",

            "Vegetation": "green"

        }

    )

    fig.update_layout(

        showlegend=False

    )

    st.plotly_chart(

        fig,

        width="stretch"

    )

    st.caption(

        "Smoke contribution is calculated internally "
        "and included in the overall risk score."

    )

    # ==========================================
    # STORE SENSOR HISTORY
    # ==========================================

    if "phase27_history" not in st.session_state:

        st.session_state.phase27_history = []

    if st.button(

        "Record Sensor Reading",

        key="phase27_record"

    ):

        record = {

            "Timestamp": datetime.now(),

            "Temperature": temperature,

            "Humidity": humidity,

            "Smoke Detection": smoke_status,

            "Vegetation": leaf_density,

            "Fire Risk": round(fire_risk, 2),

            "Risk Level": risk_level

        }

        st.session_state.phase27_history.append(

            record

        )

        st.success(

            "Sensor reading recorded successfully."

        )

    # ==========================================
    # HISTORICAL MONITORING
    # ==========================================

    st.subheader("Sensor Monitoring History")

    if st.session_state.phase27_history:

        history_df = pd.DataFrame(

            st.session_state.phase27_history

        )

        # Convert older numerical smoke records
        if "Smoke" in history_df.columns:

            old_smoke_status = history_df["Smoke"].apply(

                lambda value:

                "UNKNOWN"

                if pd.isna(value)

                else (

                    "SMOKE DETECTED"

                    if float(value) >= SMOKE_THRESHOLD

                    else "NO SMOKE"

                )

            )

            if "Smoke Detection" in history_df.columns:

                history_df["Smoke Detection"] = (

                    history_df["Smoke Detection"].fillna(

                        old_smoke_status

                    )

                )

            else:

                history_df["Smoke Detection"] = (
                    old_smoke_status
                )

            history_df = history_df.drop(

                columns=["Smoke"]

            )

        st.dataframe(

            history_df,

            width="stretch",

            hide_index=True

        )

        # Historical fire risk trend
        fig_history = px.line(

            history_df,

            x="Timestamp",

            y="Fire Risk",

            markers=True,

            title="Historical Sensor-Based Fire Risk Trend"

        )

        fig_history.update_layout(

            xaxis_title="Time",

            yaxis_title="Fire Risk Score",

            yaxis_range=[0, 100]

        )

        st.plotly_chart(

            fig_history,

            width="stretch"

        )

        # Download monitoring report
        st.download_button(

            "Download IoT Sensor Report",

            data=history_df.to_csv(index=False),

            file_name="phase27_iot_sensor_data.csv",

            mime="text/csv",

            key="phase27_download"

        )

    else:

        st.info(

            "No sensor readings recorded yet. "
            "Click Record Sensor Reading to begin."

        )

    # ==========================================
    # SYSTEM INFORMATION
    # ==========================================

    st.caption(

        "Academic prototype using simulated environmental "
        "sensor readings and weighted multi-sensor fusion. "
        "The risk score is a rule-based estimate, not a "
        "validated fire probability. Actual hardware "
        "monitoring requires physical sensors and "
        "LoRa or MQTT communication."

    )