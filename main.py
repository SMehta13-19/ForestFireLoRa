import streamlit as st
import random
import math
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px

from forest_3d import create_forest
from fire_risk_prediction import display_phase26
from mqtt import display_phase28
from publisher import display_phase29
from mqtt_autorefresh import display_phase30
from heatmap import display_phase33
from live_mqtt import display_phase35
from automated_alert import display_phase36
from system import display_phase37
from lora_simulator import (
    calculate_link,
    estimate_range,
    compare_configurations,
    calculate_time_on_air
)

# ==========================================
# SYSTEM CONFIGURATION
# ==========================================

PROJECT_TITLE = (
    "An IoT-Based Forest Fire Detection System "
    "Using Multi-Sensor Fusion, LoRa Communication, "
    "and Machine Learning"
)

SMOKE_THRESHOLD = 250

RANGE_LIMIT = 30

CODING_RATE = 5

PAYLOAD_BYTES = 32


st.set_page_config(
    page_title=PROJECT_TITLE,
    layout="wide"
)

# ==========================================
# LORA TRANSMISSION AIRTIME
# ==========================================

def calculate_airtime(
    spreading_factor,
    bandwidth_khz,
    payload_bytes=32,
    coding_rate=5
):

    bandwidth_hz = bandwidth_khz * 1000

    symbol_duration = (
        2 ** spreading_factor
    ) / bandwidth_hz

    # Low data rate optimization
    de = int(symbol_duration > 0.016)

    # Explicit header mode
    ih = 0

    # CRC enabled
    crc = 1

    preamble_symbols = 8

    numerator = (
        8 * payload_bytes
        - 4 * spreading_factor
        + 28
        + 16 * crc
        - 20 * ih
    )

    denominator = (
        4 * (spreading_factor - 2 * de)
    )

    payload_symbols = 8 + max(
        math.ceil(numerator / denominator)
        * coding_rate,
        0
    )

    preamble_duration = (
        preamble_symbols + 4.25
    ) * symbol_duration

    payload_duration = (
        payload_symbols * symbol_duration
    )

    return (
        preamble_duration + payload_duration
    ) * 1000

# ==========================================
# VIRTUAL SENSOR GENERATION
# ==========================================

def generate_sensor_readings(fire_mode):

    if fire_mode:

        return {
            "Temperature": random.uniform(60, 80),
            "Humidity": random.uniform(15, 30),
            "Smoke": random.uniform(400, 800),
            "Flame": 1,
            "Leaf Density": random.uniform(65, 90)
        }

    return {
        "Temperature": random.uniform(25, 38),
        "Humidity": random.uniform(40, 75),
        "Smoke": random.uniform(10, 100),
        "Flame": 0,
        "Leaf Density": random.uniform(40, 85)
    }

# ==========================================
# LORA COMPARISON CHART
# ==========================================

def create_comparison_chart(
    baseline,
    improved,
    title,
    y_label,
    suffix=""
):

    fig = go.Figure()

    fig.add_trace(
        go.Bar(
            x=["Baseline SF7", "Improved SF12"],
            y=[baseline, improved],
            marker_color=["#E76F51", "#2A9D8F"],
            text=[
                f"{baseline:.2f}{suffix}",
                f"{improved:.2f}{suffix}"
            ],
            textposition="auto"
        )
    )

    fig.update_layout(
        title=title,
        yaxis_title=y_label,
        height=320,
        showlegend=False,
        margin=dict(
            l=20,
            r=20,
            t=50,
            b=30
        )
    )

    return fig

# ==========================================
# DASHBOARD TITLE
# ==========================================

st.title(PROJECT_TITLE)

st.caption(
    "IoT-based environmental monitoring, "
    "LoRa range optimization and early fire warning"
)

st.info(
    "Academic prototype: environmental readings, "
    "LoRa performance and Machine Learning training "
    "data are simulated unless otherwise specified."
)

# ==========================================
# SIDEBAR CONTROLS
# ==========================================

st.sidebar.header("Simulation Controls")

fire_mode = st.sidebar.toggle(
    "Simulate Fire Emergency",
    value=False
)

refresh_sensors = st.sidebar.button(
    "Refresh Virtual Sensors",
    key="refresh_virtual_sensors"
)

st.sidebar.divider()

st.sidebar.header("LoRa Configuration")

sf = st.sidebar.selectbox(
    "Spreading Factor",
    [7, 8, 9, 10, 11, 12],
    index=5
)

bw = st.sidebar.selectbox(
    "Bandwidth (kHz)",
    [125, 250, 500],
    index=0
)

distance = st.sidebar.slider(
    "Transmission Distance (km)",
    min_value=0.5,
    max_value=30.0,
    value=3.0,
    step=0.1
)

environment = st.sidebar.selectbox(
    "Environment",
    [
        "Open Ground",
        "Light Forest",
        "Dense Forest",
        "Mountain Blockage"
    ],
    index=2
)

# ==========================================
# STABLE SENSOR SIMULATION
# ==========================================

if (
    "virtual_sensor_data" not in st.session_state
    or st.session_state.get("previous_fire_mode") != fire_mode
    or refresh_sensors
):

    st.session_state.virtual_sensor_data = (
        generate_sensor_readings(fire_mode)
    )

    st.session_state.previous_fire_mode = fire_mode

sensor_data = st.session_state.virtual_sensor_data

temperature = sensor_data["Temperature"]

humidity = sensor_data["Humidity"]

smoke = sensor_data["Smoke"]

flame = sensor_data["Flame"]

leaf_density = sensor_data["Leaf Density"]

smoke_detected = smoke >= SMOKE_THRESHOLD

# ==========================================
# MULTI-SENSOR FIRE RISK CALCULATION
# ==========================================

temp_score = min(
    max((temperature - 30) / 30 * 25, 0),
    25
)

humidity_score = min(
    max((60 - humidity) / 60 * 20, 0),
    20
)

smoke_score = min(
    max(smoke / 500 * 30, 0),
    30
)

leaf_score = leaf_density / 100 * 15

flame_score = 10 if flame else 0

risk = round(
    temp_score
    + humidity_score
    + smoke_score
    + leaf_score
    + flame_score
)

risk = min(max(risk, 0), 100)

# ==========================================
# FIRE DETECTION AND EARLY WARNING
# ==========================================

st.header("Forest Fire Detection")

if flame and smoke_detected:

    st.error(
        "SIMULATED FIRE ALERT — "
        "Smoke and flame detected."
    )

elif smoke_detected:

    st.error(
        "SMOKE DETECTED — "
        "Verify the sensor location."
    )

elif flame:

    st.error(
        "FLAME DETECTED — "
        "Verify the sensor location."
    )

elif risk >= 65:

    st.warning(
        "HIGH RISK — Elevated calculated fire risk."
    )

elif risk >= 40:

    st.warning(
        "PRE-WARNING — Monitor environmental conditions."
    )

else:

    st.success(
        "NORMAL — No simulated fire alert."
    )

# ==========================================
# VIRTUAL ENVIRONMENTAL SENSOR READINGS
# ==========================================

st.subheader("Virtual Sensor Readings")

col1, col2, col3 = st.columns(3)

col1.metric(
    "Temperature",
    f"{temperature:.1f} °C"
)

col2.metric(
    "Humidity",
    f"{humidity:.1f}%"
)

col3.metric(
    "Leaf Density",
    f"{leaf_density:.1f}%"
)

col1, col2 = st.columns(2)

with col1:
    st.write("**Smoke Detection**")
    if smoke_detected:
        st.error("SMOKE DETECTED")

    else:
        st.success("NO SMOKE")

with col2:
    st.write("**Flame Detection**")

    if flame:
        st.error("FLAME DETECTED")

    else:
        st.success("NO FLAME")

# ==========================================
# FIRE RISK INDEX
# ==========================================

st.subheader("Multi-Sensor Fire Risk Index")

st.metric(
    "Calculated Fire Risk",
    f"{risk}/100"
)

st.progress(risk / 100)

# ==========================================
# SENSOR CONTRIBUTION ANALYSIS
# ==========================================

with st.expander(
    "Sensor Contribution Analysis",
    expanded=True
):

    contribution_df = pd.DataFrame({
        "Sensor": [
            "Temperature",
            "Humidity",
            "Smoke",
            "Leaf Density",
            "Flame"
        ],

        "Risk Points": [
            temp_score,
            humidity_score,
            smoke_score,
            leaf_score,
            flame_score
        ]
    })

    fig_risk = px.bar(
        contribution_df,
        x="Sensor",
        y="Risk Points",
        text_auto=".1f",
        title="Contribution of Sensors to Fire Risk"
    )

    fig_risk.update_layout(
        height=320,
        showlegend=False
    )

    st.plotly_chart(
        fig_risk,
        width="stretch"
    )

    st.caption(
        "The chart displays calculated risk contributions, "
        "not numerical smoke sensor readings."
    )

# ==========================================
# LORA COMMUNICATION SYSTEM
# ==========================================

st.divider()

st.header("LoRa Communication & Range Optimization")

result = calculate_link(
    distance,
    sf,
    bw,
    CODING_RATE,
    environment
)

eestimated_range = estimate_range(
    sf,
    bw,
    CODING_RATE,
    environment,
    capped=False
)

selected_airtime = calculate_airtime(
    sf,
    bw,
    PAYLOAD_BYTES,
    CODING_RATE
)

# ==========================================
# SELECTED CONFIGURATION RESULTS
# ==========================================

st.caption(
    f"Selected configuration: SF{sf} | "
    f"{bw} kHz | {distance:.1f} km | "
    f"{environment} | CR 4/5"
)

col1, col2, col3 = st.columns(3)

col1.metric(
    "Modeled RSSI",
    f"{result['RSSI']:.2f} dBm"
)

col2.metric(
    "Modeled Packet Delivery",
    f"{result['Packet Delivery']:.1f}%"
)

col3.metric(
    "Modeled Packet Loss",
    f"{result['Packet Loss']:.1f}%"
)

col1, col2, col3 = st.columns(3)

estimated_range = estimate_range(
    sf,
    bw,
    CODING_RATE,
    environment,
    capped=False
)

range_label = f"{estimated_range:.2f} km"

col1.metric(
    "Analytical Modeled Range",
    range_label
)

col2.metric(

    "Modeled Link Margin",
    f"{result['Link Margin']:.2f} dB"
)

col3.metric(
    "Estimated Packet Airtime",
    f"{selected_airtime:.1f} ms"
)

# ==========================================
# SIMULATED LINK STATUS
# ==========================================

if result["Packet Delivery"] >= 90:

    st.success(
        "Strong modeled LoRa link under "
        "the selected conditions."
    )

elif result["Packet Delivery"] >= 50:

    st.warning(
        "Moderate modeled LoRa link. "
        "Evaluate alternative configurations."
    )

else:

    st.error(
        "Weak modeled LoRa link. "
        "Evaluate spreading factor, bandwidth "
        "or gateway placement."
    )

# ==========================================
# BASELINE VS IMPROVED CONFIGURATION
# ==========================================

baseline_sf = 7
improved_sf = 12

comparison = compare_configurations(
    distance,
    bw,
    CODING_RATE,
    environment
)

baseline_link = comparison["Baseline"]
improved_link = comparison["Optimized"]

baseline_range = comparison["Baseline Range"]
improved_range = comparison["Optimized Range"]

baseline_airtime = baseline_link["Time on Air"]
improved_airtime = improved_link["Time on Air"]

margin_gain = comparison[
    "Link Margin Improvement (dB)"
]

delivery_gain = comparison[
    "Packet Delivery Improvement (pp)"
]

range_gain = comparison["Range Improvement (%)"]

range_multiplier = (
    improved_range / baseline_range
    if baseline_range > 0
    else None
)

# ==========================================
# RANGE OPTIMIZATION RESULTS
# ==========================================

st.subheader("LoRa Range Optimization Results")

col1, col2, col3 = st.columns(3)

col1.metric(
    "Baseline Range — SF7",
    f"{baseline_range:.2f} km"
)

col2.metric(
    "Optimized Range — SF12",
    f"{improved_range:.2f} km"
)

col3.metric(
    "Modeled Range Improvement",
    f"+{range_gain:.2f}%"
    if range_gain is not None
    else "Unavailable"
)

if range_gain is not None and range_gain > 0:

    st.success(
        f"LoRa range optimization achieved: "
        f"{range_gain:.2f}% analytical modeled "
        f"range improvement using SF12 over SF7."
    )

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Range Multiplier",
        f"{range_multiplier:.2f}x"
    )

    col2.metric(
        "Additional Modeled Range",
        f"{improved_range - baseline_range:.2f} km"
    )

    col3.metric(
        "Receiver Sensitivity Gain",
        f"+{margin_gain:.2f} dB"
    )

else:

    st.warning(
        "Range improvement could not be calculated "
        "for the selected configuration."
    )

if improved_range > RANGE_LIMIT:

    st.info(
        f"The analytical range exceeds the "
        f"{RANGE_LIMIT} km demonstration limit. "
        "This is a mathematical estimate and "
        "requires physical field validation."
    )

st.caption(
    "Both configurations use identical bandwidth, "
    "coding rate, environmental conditions, "
    "transmission power and antenna parameters."
)

# ==========================================
# PERFORMANCE COMPARISON TABLE
# ==========================================

comparison_df = pd.DataFrame({

    "Performance Parameter": [
        "Spreading Factor",
        "Bandwidth",
        "Coding Rate",
        "Modeled RSSI",
        "Modeled Link Margin",
        "Modeled Packet Delivery",
        "Modeled Packet Loss",
        "Search-Limited Range",
        "Estimated Packet Airtime"
    ],

    "Baseline Configuration": [
        "SF7",
        f"{bw} kHz",
        "4/5",
        f"{baseline_link['RSSI']:.2f} dBm",
        f"{baseline_link['Link Margin']:.2f} dB",
        f"{baseline_link['Packet Delivery']:.1f}%",
        f"{baseline_link['Packet Loss']:.1f}%",
        f"{baseline_range:.2f} km",
        f"{baseline_airtime:.1f} ms"
    ],

    "Improved Configuration": [
        "SF12",
        f"{bw} kHz",
        "4/5",
        f"{improved_link['RSSI']:.2f} dBm",
        f"{improved_link['Link Margin']:.2f} dB",
        f"{improved_link['Packet Delivery']:.1f}%",
        f"{improved_link['Packet Loss']:.1f}%",
        f"{improved_range:.2f} km",
        f"{improved_airtime:.1f} ms"
    ]
})

st.dataframe(
    comparison_df,
    width="stretch",
    hide_index=True
)

col1, col2, col3 = st.columns(3)

col1.metric(
    "Link Margin Gain",
    f"{margin_gain:+.2f} dB"
)

col2.metric(
    "Packet Delivery Gain",
    f"{delivery_gain:+.1f} pp"
)

col3.metric(
    "Airtime Multiplier",
    f"{improved_airtime / baseline_airtime:.1f}x"
)

# ==========================================
# COMPACT LORA COMPARISON CHARTS
# ==========================================

tab1, tab2, tab3, tab4 = st.tabs([

    "Range",
    "Link Margin",
    "Packet Delivery",
    "Airtime"
])

with tab1:

    fig_range = create_comparison_chart(
        baseline_range,
        improved_range,
        "LoRa Communication Range Comparison",
        "Search-Limited Range (km)",
        " km"
    )

    st.plotly_chart(
        fig_range,
        width="stretch",
        key="lora_range_comparison"
    )

with tab2:

    fig_margin = create_comparison_chart(
        baseline_link["Link Margin"],
        improved_link["Link Margin"],
        "LoRa Link Margin Comparison",
        "Link Margin (dB)",
        " dB"
    )

    st.plotly_chart(
        fig_margin,
        width="stretch",
        key="lora_margin_comparison"
    )

with tab3:

    fig_delivery = create_comparison_chart(
        baseline_link["Packet Delivery"],
        improved_link["Packet Delivery"],
        "Modeled Packet Delivery Comparison",
        "Packet Delivery (%)",
        "%"
    )

    fig_delivery.update_yaxes(
        range=[0, 105]
    )

    st.plotly_chart(
        fig_delivery,
        width="stretch",
        key="lora_delivery_comparison"
    )

with tab4:

    fig_airtime = create_comparison_chart(
        baseline_airtime,
        improved_airtime,
        "LoRa Packet Airtime Comparison",
        "Airtime (ms)",
        " ms"
    )

    st.plotly_chart(
        fig_airtime,
        width="stretch",
        key="lora_airtime_comparison"
    )

    st.caption(
        "Airtime assumptions: 32-byte payload, "
        "8-symbol preamble, explicit header, "
        "CRC enabled and coding rate 4/5."
    )

    st.warning(
        "Higher spreading factors improve modeled "
        "receiver sensitivity but increase airtime "
        "and may increase transmission energy consumption."
    )

# ==========================================
# LORA PERFORMANCE REPORT
# ==========================================

st.download_button(

    label="Download LoRa Performance Report",
    data=comparison_df.to_csv(index=False),
    file_name="lora_performance_comparison.csv",
    mime="text/csv",
    key="download_lora_performance"
)

with st.expander(
    "LoRa Model Assumptions and Limitations"
):

    st.markdown(
        """
        ### Radio Configuration

        - Operating frequency: 433 MHz.
        - Transmission power: 14 dBm.
        - Transmitter antenna gain: 2 dBi.
        - Receiver antenna gain: 2 dBi.
        - System losses: 2 dB.
        - Fade margin: 10 dB.
        - Baseline spreading factor: SF7.
        - Optimized spreading factor: SF12.
        - Coding rate: 4/5.

        ### Range Optimization

        - Higher spreading factors improve receiver
          sensitivity and link margin.
        - Both configurations use identical
          environmental and radio conditions.
        - Range is calculated using an analytical
          log-distance path loss model.
        - The interactive transmission distance
          is limited to 30 km.
        - Analytical range estimates may exceed
          the interactive demonstration limit.

        ### Limitations

        - Estimated range is not measured
          physical communication range.
        - Packet delivery and packet loss
          are modeled estimates.
        - Packet airtime is calculated theoretically.
        - Higher spreading factors increase
          airtime and may increase energy consumption.
        - Actual communication range depends on
          terrain, vegetation, interference,
          antenna placement and hardware.
        - Physical field testing is required
          to validate the modeled results.
        """
    )

# ==========================================
# 3D FOREST NETWORK VISUALIZATION
# ==========================================

st.divider()

st.header("Forest Network Visualization")

forest_fig = create_forest()

st.plotly_chart(
    forest_fig,
    width="stretch",
    key="forest_network_visualization"
)

st.caption(
    "Illustrative forest sensor nodes and LoRa gateway. "
    "The visualization does not represent measured coverage."
)

# ==========================================
# IOT COMMUNICATION
# ==========================================

st.divider()

st.header("IoT Sensor Communication")

with st.expander(
    "MQTT Receiver Configuration",
    expanded=True
):

    display_phase28()

with st.expander(
    "MQTT Sensor Publisher",
    expanded=False
):

    display_phase29()

with st.expander(
    "Dashboard Refresh Settings",
    expanded=False
):

    display_phase30()

# ==========================================
# CHECK LIVE MQTT DATA AVAILABILITY
# ==========================================

receiver = st.session_state.get(
    "phase28_receiver"
)

latest_mqtt_data = {}

mqtt_connected = False

if receiver is not None:

    with receiver.lock:

        latest_mqtt_data = receiver.latest_data.copy()

        mqtt_connected = receiver.connected

# ==========================================
# LIVE PREDICTION AND AUTOMATED ALERTS
# ==========================================

if latest_mqtt_data and mqtt_connected:

    st.divider()

    st.header("Live Forest Fire Monitoring")

    display_phase35()

    display_phase36()

# ==========================================
# MQTT PREDICTION HISTORY
# ==========================================

# Support both existing history keys.
# Internal legacy identifiers are not displayed.

history_records = (
    st.session_state.get("mqtt_history")
    or st.session_state.get("mqtt_ai_history")
    or []
)

mqtt_history_df = pd.DataFrame(history_records)

# ==========================================
# HISTORICAL ANALYTICS
# ==========================================

if not mqtt_history_df.empty:

    required_columns = [

        "Time",
        "Temperature",
        "Humidity",
        "Smoke",
        "Leaf Density",
        "Fire Probability"
    ]

    if all(
        column in mqtt_history_df.columns
        for column in required_columns
    ):

        mqtt_history_df = mqtt_history_df.copy()

        mqtt_history_df["Fire Probability"] = (
            pd.to_numeric(
                mqtt_history_df["Fire Probability"],
                errors="coerce"
            )
        )

        smoke_values = pd.to_numeric(
            mqtt_history_df["Smoke"],
            errors="coerce"
        )

        mqtt_history_df["Smoke Detection"] = (
            smoke_values.map(
                lambda value:
                "UNKNOWN"
                if pd.isna(value)
                else (
                    "SMOKE DETECTED"
                    if value >= SMOKE_THRESHOLD
                    else "NO SMOKE"
                )
            )
        )

        display_history = mqtt_history_df.drop(
            columns=["Smoke"],
            errors="ignore"
        )

        st.divider()

        st.header("Fire History & Analytics")

        if not mqtt_connected:

            st.caption(
                "Displaying stored session history. "
                "The MQTT receiver is disconnected."
            )

        # Historical graphs require multiple readings.

        if len(mqtt_history_df) >= 2:

            trend_df = mqtt_history_df.set_index(
                "Time"
            )

            tab1, tab2, tab3 = st.tabs([
                "Environmental Trends",
                "Fire Risk Trend",
                "Smoke Detection History"
            ])

            with tab1:

                st.line_chart(
                    trend_df[
                        ["Temperature", "Humidity"]
                    ]
                )

                st.line_chart(
                    trend_df[["Leaf Density"]]
                )

            with tab2:

                st.area_chart(
                    trend_df[["Fire Probability"]]
                )

            with tab3:

                fig_smoke = px.scatter(
                    mqtt_history_df,
                    x="Time",
                    y="Smoke Detection",
                    color="Smoke Detection",
                    color_discrete_map={
                        "SMOKE DETECTED": "red",
                        "NO SMOKE": "green",
                        "UNKNOWN": "gray"
                    },

                    title="Historical Smoke Detection"
                )

                fig_smoke.update_layout(
                    height=300,
                    showlegend=False
                )

                st.plotly_chart(
                    fig_smoke,
                    width="stretch",
                    key="historical_smoke_detection"
                )

        # ======================================
        # FIRE INCIDENT HISTORY
        # ======================================

        incident_mask = (
            mqtt_history_df["Fire Probability"] >= 75
        ) | (
            mqtt_history_df["Smoke Detection"]
            == "SMOKE DETECTED"
        )

        if "Risk Level" in mqtt_history_df.columns:

            incident_mask = incident_mask | (
                mqtt_history_df["Risk Level"]
                .astype(str)
                .str.upper()
                .isin(["HIGH", "CRITICAL"])
            )

        incidents_df = display_history.loc[
            incident_mask
        ]

        if not incidents_df.empty:

            st.subheader("Fire Incident History")
            st.dataframe(
                incidents_df,
                width="stretch",
                hide_index=True
            )

        # ======================================
        # SENSOR HISTORY AND REPORT
        # ======================================

        with st.expander("Environmental Sensor History"):

            st.dataframe(
                display_history,
                width="stretch",
                hide_index=True
            )

        col1, col2 = st.columns(2)

        with col1:
            st.download_button(
                label="Download Sensor History",
                data=display_history.to_csv(index=False),
                file_name="forest_fire_sensor_history.csv",
                mime="text/csv",
                key="download_fire_history"
            )

        with col2:
            if st.button(
                "Clear Historical Data",
                key="clear_fire_history"
            ):

                st.session_state.mqtt_history = []
                st.session_state.mqtt_ai_history = []
                st.rerun()

        st.caption(
            "Historical readings are stored "
            "for the current Streamlit session."
        )

# ==========================================
# GEOSPATIAL FIRE RISK MONITORING
# ==========================================

st.divider()
display_phase33()

# ==========================================
# MACHINE LEARNING MODEL EVALUATION
# ==========================================

st.divider()
display_phase26()

# ==========================================
# SYSTEM INTEGRATION STATUS
# ==========================================

st.divider()

with st.expander(
    "System Integration & Health Monitor",
    expanded=False
):

    display_phase37()

# ==========================================
# PROJECT FOOTER
# ==========================================

st.divider()

st.caption(

    "IoT-Based Forest Fire Detection System | "
    "Multi-Sensor Fusion | "
    "LoRa Communication | "
    "Machine Learning | Academic Prototype"
)