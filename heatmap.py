import streamlit as st
import pandas as pd
import folium
import random
import math

from folium.plugins import HeatMap
from streamlit_folium import st_folium
from fire_prediction import predict_fire_risk


# ==========================================
# SYSTEM CONFIGURATION
# ==========================================

CENTER_LAT = 22.7196
CENTER_LON = 75.8577

SENSOR_COUNT = 20

SMOKE_THRESHOLD = 250

RISK_COLORS = {

    "LOW": "#2A9D8F",

    "MODERATE": "#E9C46A",

    "HIGH": "#F4A261",

    "CRITICAL": "#E63946",

    "UNKNOWN": "#808080"

}


# ==========================================
# FIRE RISK CLASSIFICATION
# ==========================================

def classify_risk(probability):

    if probability is None:

        return "UNKNOWN"

    elif probability >= 75:

        return "CRITICAL"

    elif probability >= 50:

        return "HIGH"

    elif probability >= 25:

        return "MODERATE"

    else:

        return "LOW"


# ==========================================
# GENERATE SIMULATED FOREST SENSOR NETWORK
# ==========================================

def generate_sensors(existing_sensors=None):

    sensors = []

    for i in range(SENSOR_COUNT):

        # Preserve sensor locations during refresh

        if existing_sensors and i < len(existing_sensors):

            latitude = existing_sensors[i]["Latitude"]

            longitude = existing_sensors[i]["Longitude"]

        else:

            latitude = (

                CENTER_LAT + random.uniform(-0.15, 0.15)

            )

            longitude = (

                CENTER_LON + random.uniform(-0.15, 0.15)

            )


        # ==================================
        # SIMULATED ENVIRONMENTAL READINGS
        # ==================================

        temperature = round(

            random.uniform(25, 50), 2

        )

        humidity = round(

            random.uniform(20, 80), 2

        )

        smoke = round(

            random.uniform(0, 500), 2

        )

        vegetation = round(

            random.uniform(30, 90), 2

        )


        # ==================================
        # INTERNAL SMOKE DETECTION
        # ==================================

        smoke_detected = smoke >= SMOKE_THRESHOLD

        smoke_status = (

            "SMOKE DETECTED"

            if smoke_detected

            else "NO SMOKE"

        )


        # ==================================
        # MACHINE LEARNING PREDICTION
        # ==================================

        probability = None

        try:

            status, probability, prediction = (

                predict_fire_risk(

                    temperature,

                    humidity,

                    smoke,

                    vegetation

                )

            )

            probability = float(probability)

            if (

                not math.isfinite(probability)

                or not 0 <= probability <= 100

            ):

                raise ValueError(

                    "Invalid model probability."

                )

        except Exception:

            probability = None


        # ==================================
        # FIRE RISK CLASSIFICATION
        # ==================================

        model_risk = classify_risk(probability)

        final_risk = model_risk


        # Independent smoke alert

        if smoke_detected and final_risk in (

            "LOW",

            "MODERATE",

            "UNKNOWN"

        ):

            final_risk = "HIGH"


        # ==================================
        # STORE SENSOR INFORMATION
        # ==================================

        sensors.append({

            "Sensor": f"Sensor {i + 1:02d}",

            "Latitude": latitude,

            "Longitude": longitude,

            "Temperature": temperature,

            "Humidity": humidity,

            "Smoke": smoke,

            "Smoke Detection": smoke_status,

            "Leaf Density": vegetation,

            "Fire Probability": (

                round(probability, 2)

                if probability is not None

                else None

            ),

            "ML Risk Level": model_risk,

            "Risk Level": final_risk,

            "Color": RISK_COLORS[final_risk]

        })

    return sensors


# ==========================================
# CREATE COMBINED INTERACTIVE MAP
# ==========================================

def create_sensor_map(sensors):

    forest_map = folium.Map(

        location=[CENTER_LAT, CENTER_LON],

        zoom_start=11,

        tiles="OpenStreetMap",

        control_scale=True

    )


    # ======================================
    # SENSOR MARKER LAYER
    # ======================================

    marker_layer = folium.FeatureGroup(

        name="Forest Sensor Locations",

        show=True

    )


    # ======================================
    # FIRE PROBABILITY HEATMAP LAYER
    # ======================================

    heatmap_layer = folium.FeatureGroup(

        name="ML Fire Probability Heatmap",

        show=False

    )

    heat_data = []


    # ======================================
    # ADD SENSOR MARKERS
    # ======================================

    for sensor in sensors:

        probability = sensor["Fire Probability"]

        probability_text = (

            f"{probability:.2f}%"

            if probability is not None

            else "Unavailable"

        )

        popup_text = f"""
        <div style="width:220px">
            <b>{sensor['Sensor']}</b>
            <hr>
            Temperature:
            {sensor['Temperature']:.1f} °C<br>

            Humidity:
            {sensor['Humidity']:.1f}%<br>

            Leaf Density:
            {sensor['Leaf Density']:.1f}%<br>

            Smoke:
            {sensor['Smoke Detection']}<br>

            ML Fire Probability:
            {probability_text}<br>

            Final Alert Level:
            <b>{sensor['Risk Level']}</b>
        </div>
        """

        folium.CircleMarker(

            location=[

                sensor["Latitude"],

                sensor["Longitude"]

            ],

            radius=9,

            color=sensor["Color"],

            fill=True,

            fill_color=sensor["Color"],

            fill_opacity=0.85,

            weight=2,

            popup=folium.Popup(

                popup_text,

                max_width=300

            ),

            tooltip=(

                f"{sensor['Sensor']} — "

                f"{sensor['Risk Level']}"

            )

        ).add_to(marker_layer)


        # Add only valid model predictions

        if probability is not None:

            heat_data.append([

                sensor["Latitude"],

                sensor["Longitude"],

                probability / 100

            ])


    marker_layer.add_to(forest_map)


    # ======================================
    # ADD HEATMAP WHEN DATA IS AVAILABLE
    # ======================================

    if heat_data:

        HeatMap(

            heat_data,

            radius=25,

            blur=20,

            min_opacity=0.2,

            gradient={

                0.2: "blue",

                0.4: "green",

                0.6: "yellow",

                0.8: "orange",

                1.0: "red"

            }

        ).add_to(heatmap_layer)

        heatmap_layer.add_to(forest_map)


    # ======================================
    # MAP LAYER CONTROLS
    # ======================================

    folium.LayerControl(

        collapsed=False

    ).add_to(forest_map)

    return forest_map


# ==========================================
# GEOSPATIAL MONITORING DASHBOARD
# ==========================================

def display_phase33():

    st.header("Geospatial Fire Risk Monitoring")

    st.caption(

        "Simulated environmental sensor network "
        "with location-based fire risk visualization."

    )


    # ======================================
    # INITIALIZE SENSOR NETWORK
    # ======================================

    existing_sensors = st.session_state.get(

        "phase33_sensors",

        []

    )

    required_fields = {

        "Temperature",

        "Humidity",

        "Smoke",

        "Smoke Detection",

        "Leaf Density",

        "Fire Probability",

        "Risk Level",

        "Latitude",

        "Longitude",

        "Sensor",

        "Color"

    }

    if (

        len(existing_sensors) != SENSOR_COUNT

        or not all(

            required_fields.issubset(sensor)

            for sensor in existing_sensors

        )

    ):

        st.session_state.phase33_sensors = (

            generate_sensors(existing_sensors)

        )


    # ======================================
    # REFRESH ENVIRONMENTAL CONDITIONS
    # ======================================

    if st.button(

        "Refresh Simulated Sensor Readings",

        key="phase33_refresh_sensors"

    ):

        st.session_state.phase33_sensors = (

            generate_sensors(

                st.session_state.phase33_sensors

            )

        )


    sensors = st.session_state.phase33_sensors

    df = pd.DataFrame(sensors)


    # ======================================
    # SENSOR NETWORK SUMMARY
    # ======================================

    smoke_count = int(

        (

            df["Smoke Detection"]

            == "SMOKE DETECTED"

        ).sum()

    )

    high_risk_count = int(

        df["Risk Level"].isin(

            ["HIGH", "CRITICAL"]

        ).sum()

    )

    valid_probabilities = pd.to_numeric(

        df["Fire Probability"],

        errors="coerce"

    ).dropna()


    col1, col2, col3, col4 = st.columns(4)

    col1.metric(

        "Sensor Nodes",

        len(df)

    )

    col2.metric(

        "Smoke Alerts",

        smoke_count

    )

    col3.metric(

        "High / Critical",

        high_risk_count

    )

    col4.metric(

        "Mean ML Probability",

        (

            f"{valid_probabilities.mean():.2f}%"

            if not valid_probabilities.empty

            else "Unavailable"

        )

    )


    # ======================================
    # NETWORK ALERT STATUS
    # ======================================

    if smoke_count > 0:

        st.error(

            f"SMOKE DETECTED at {smoke_count} "

            "simulated sensor location(s)."

        )

    else:

        st.success(

            "NO SMOKE detected across the "

            "simulated sensor network."

        )


    # ======================================
    # MODEL AVAILABILITY WARNING
    # ======================================

    unavailable_count = (

        len(df) - len(valid_probabilities)

    )

    if unavailable_count > 0:

        st.warning(

            f"Model predictions unavailable for "

            f"{unavailable_count} sensor node(s). "

            "Independent smoke detection remains active."

        )


    # ======================================
    # COMBINED GEOSPATIAL MAP
    # ======================================

    forest_map = create_sensor_map(sensors)

    st_folium(

        forest_map,

        width=None,

        height=500,

        key="phase33_forest_map",

        returned_objects=[]

    )


    # ======================================
    # MAP LEGEND
    # ======================================

    st.markdown(

        """

        🟢 **Low** ·
        🟡 **Moderate** ·
        🟠 **High** ·
        🔴 **Critical** ·
        ⚪ **Unknown**

        """

    )

    st.caption(

        "Use the map layer controls to switch between "

        "sensor locations and the ML probability heatmap."

    )


    # ======================================
    # FIRE RISK DISTRIBUTION
    # ======================================

    risk_counts = df["Risk Level"].value_counts()

    with st.expander("Sensor Risk Distribution"):

        col1, col2, col3, col4 = st.columns(4)

        col1.metric(

            "Low",

            int(risk_counts.get("LOW", 0))

        )

        col2.metric(

            "Moderate",

            int(risk_counts.get("MODERATE", 0))

        )

        col3.metric(

            "High",

            int(risk_counts.get("HIGH", 0))

        )

        col4.metric(

            "Critical",

            int(risk_counts.get("CRITICAL", 0))

        )

        if risk_counts.get("UNKNOWN", 0) > 0:

            st.caption(

                f"Unknown risk: "

                f"{risk_counts.get('UNKNOWN', 0)} node(s)"

            )

        distribution_df = pd.DataFrame({

            "Risk Level": [

                "LOW",

                "MODERATE",

                "HIGH",

                "CRITICAL",

                "UNKNOWN"

            ],

            "Sensor Nodes": [

                int(risk_counts.get("LOW", 0)),

                int(risk_counts.get("MODERATE", 0)),

                int(risk_counts.get("HIGH", 0)),

                int(risk_counts.get("CRITICAL", 0)),

                int(risk_counts.get("UNKNOWN", 0))

            ]

        })

        st.bar_chart(

            distribution_df.set_index("Risk Level")

        )


    # ======================================
    # SENSOR LOCATION DETAILS
    # ======================================

    display_df = df.drop(

        columns=["Smoke", "Color"],

        errors="ignore"

    )

    display_df = display_df.round(4)

    with st.expander(

        f"Sensor Location Details ({len(display_df)})"

    ):

        st.dataframe(

            display_df,

            width="stretch",

            hide_index=True

        )

        st.download_button(

            label="Download Geospatial Sensor Report",

            data=display_df.to_csv(index=False),

            file_name="forest_sensor_geospatial_report.csv",

            mime="text/csv",

            key="phase33_download"

        )


    # ======================================
    # SIMULATION LIMITATIONS
    # ======================================

    st.caption(

        "Sensor locations and readings are simulated. "

        "The heatmap represents relative spatial "

        "intensity of model predictions, not validated "

        "fire forecasts or measured LoRa coverage."

    )