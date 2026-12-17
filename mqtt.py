import streamlit as st
import pandas as pd
import plotly.express as px
import json
import threading
import math

import paho.mqtt.client as mqtt


# ==========================================
# SYSTEM CONFIGURATION
# ==========================================

SMOKE_THRESHOLD = 250
MAX_HISTORY = 500


# ==========================================
# MQTT SENSOR RECEIVER
# ==========================================

class ForestMQTTReceiver:

    def __init__(self):

        self.client = None
        self.connected = False
        self.lock = threading.Lock()

        self.latest_data = {}
        self.history = []

        self.status = "Disconnected"
        self.topic = "forestfire/sensors/#"


    # ======================================
    # CONNECTION CALLBACK
    # ======================================

    def on_connect(
        self,
        client,
        userdata,
        flags,
        reason_code,
        properties
    ):

        if not reason_code.is_failure:

            result, _ = client.subscribe(self.topic)

            if result == mqtt.MQTT_ERR_SUCCESS:

                self.connected = True
                self.status = "Connected"

            else:

                self.connected = False
                self.status = "Subscription failed"

        else:

            self.connected = False
            self.status = "Connection failed"


    # ======================================
    # DISCONNECTION CALLBACK
    # ======================================

    def on_disconnect(
        self,
        client,
        userdata,
        disconnect_flags,
        reason_code,
        properties
    ):

        self.connected = False
        self.status = "Disconnected"


    # ======================================
    # RECEIVE MQTT SENSOR DATA
    # ======================================

    def on_message(
        self,
        client,
        userdata,
        message
    ):

        try:

            payload = json.loads(
                message.payload.decode("utf-8")
            )

            temperature = float(payload["temperature"])
            humidity = float(payload["humidity"])
            smoke = float(payload["smoke"])
            vegetation = float(payload["vegetation"])

            # Validate incoming sensor readings

            if not all(
                math.isfinite(value)
                for value in [
                    temperature,
                    humidity,
                    smoke,
                    vegetation
                ]
            ):

                return

            if not (
                10 <= temperature <= 60
                and 0 <= humidity <= 100
                and 0 <= smoke <= 500
                and 0 <= vegetation <= 100
            ):

                return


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
            # MULTI-SENSOR FIRE RISK
            # ==================================

            temp_score = (
                (temperature - 10) / 50
            ) * 30

            humidity_score = (
                (100 - humidity) / 100
            ) * 25

            smoke_score = (
                smoke / 500
            ) * 30

            vegetation_score = (
                vegetation / 100
            ) * 15

            fire_risk = (
                temp_score
                + humidity_score
                + smoke_score
                + vegetation_score
            )

            fire_risk = max(
                0,
                min(100, fire_risk)
            )


            # ==================================
            # FIRE RISK CLASSIFICATION
            # ==================================

            if fire_risk < 25:

                risk_level = "LOW"

            elif fire_risk < 50:

                risk_level = "MODERATE"

            elif fire_risk < 75:

                risk_level = "HIGH"

            else:

                risk_level = "CRITICAL"


            # Independent smoke alert

            if smoke_detected and risk_level in (
                "LOW",
                "MODERATE"
            ):

                risk_level = "HIGH"


            # ==================================
            # STORE SENSOR RECORD
            # ==================================

            record = {

                "Timestamp": pd.Timestamp.now(),

                "Topic": message.topic,

                "Temperature": temperature,

                "Humidity": humidity,

                "Smoke": smoke,

                "Smoke Detection": smoke_status,

                "Vegetation": vegetation,

                "Fire Risk": round(fire_risk, 2),

                "Risk Level": risk_level

            }

            with self.lock:

                self.latest_data = record

                self.history.append(record)

                self.history = self.history[-MAX_HISTORY:]


        except Exception as error:

            print(
                "MQTT message processing error:",
                error
            )


    # ======================================
    # CONNECT MQTT RECEIVER
    # ======================================

    def connect(self, broker, port, topic):

        self.disconnect()

        self.topic = topic
        self.status = "Connecting..."

        with self.lock:

            self.latest_data = {}

        try:

            self.client = mqtt.Client(
                mqtt.CallbackAPIVersion.VERSION2
            )

            self.client.on_connect = self.on_connect

            self.client.on_disconnect = self.on_disconnect

            self.client.on_message = self.on_message

            self.client.connect(
                broker,
                int(port),
                60
            )

            self.client.loop_start()

        except Exception as error:

            self.disconnect()

            self.status = f"Connection error: {error}"


    # ======================================
    # DISCONNECT MQTT RECEIVER
    # ======================================

    def disconnect(self):

        if self.client is not None:

            try:

                self.client.disconnect()

                self.client.loop_stop()

            except Exception as error:

                print(
                    "MQTT disconnection error:",
                    error
                )

            finally:

                self.client = None

        self.connected = False
        self.status = "Disconnected"


# ==========================================
# MQTT RECEIVER DASHBOARD
# ==========================================

def display_phase28():

    # Initialize MQTT receiver

    if "phase28_receiver" not in st.session_state:

        st.session_state.phase28_receiver = (
            ForestMQTTReceiver()
        )

    receiver = st.session_state.phase28_receiver


    # ======================================
    # COMPACT MQTT CONFIGURATION
    # ======================================

    connection_active = (
        receiver.connected
        or receiver.status == "Connecting..."
    )

    col1, col2 = st.columns([3, 1])

    with col1:

        broker = st.text_input(

            "MQTT Broker Address",

            value="broker.hivemq.com",

            key="phase28_broker",

            disabled=connection_active

        )

    with col2:

        port = st.number_input(

            "Port",

            min_value=1,

            max_value=65535,

            value=1883,

            key="phase28_port",

            disabled=connection_active

        )

    topic = st.text_input(

        "Sensor Topic",

        value="forestfire/sensors/#",

        key="phase28_topic",

        disabled=connection_active

    )


    # ======================================
    # CONNECTION CONTROLS
    # ======================================

    col1, col2, col3 = st.columns(3)

    with col1:

        if st.button(

            "Connect",

            key="phase28_connect",

            disabled=connection_active,

            width="stretch"

        ):

            if broker.strip() and topic.strip():

                receiver.connect(
                    broker.strip(),
                    port,
                    topic.strip()
                )

                st.rerun()

            else:

                st.error(
                    "Enter a valid broker and topic."
                )

    with col2:

        if st.button(

            "Disconnect",

            key="phase28_disconnect",

            disabled=receiver.client is None,

            width="stretch"

        ):

            receiver.disconnect()

            st.rerun()

    with col3:

        if st.button(

            "Refresh",

            key="phase28_refresh",

            width="stretch"

        ):

            st.rerun()


    # ======================================
    # RETRIEVE RECEIVED SENSOR DATA
    # ======================================

    with receiver.lock:

        latest = receiver.latest_data.copy()

        history = list(receiver.history)


    # ======================================
    # CONNECTION STATUS
    # ======================================

    if receiver.connected:

        if latest:

            st.success(
                "MQTT connected — Receiving sensor data."
            )

        else:

            st.info(
                "MQTT connected — Waiting for sensor data."
            )

    elif receiver.status == "Connecting...":

        st.info("Connecting to MQTT broker...")

    elif receiver.status.startswith("Connection error"):

        st.error(receiver.status)

    elif receiver.status in (
        "Connection failed",
        "Subscription failed"
    ):

        st.error(receiver.status)

    else:

        st.warning("MQTT disconnected.")


    # ======================================
    # HIDE EMPTY SENSOR SECTIONS
    # ======================================

    if not latest and not history:

        return


    # ======================================
    # LATEST RECEIVED SENSOR READINGS
    # ======================================

    if latest:

        st.subheader("Received Sensor Readings")

        if not receiver.connected:

            st.caption(
                "Displaying the last stored reading."
            )

        col1, col2, col3 = st.columns(3)

        col1.metric(

            "Temperature",

            f"{latest['Temperature']:.1f} °C"

        )

        col2.metric(

            "Humidity",

            f"{latest['Humidity']:.1f}%"

        )

        col3.metric(

            "Vegetation Density",

            f"{latest['Vegetation']:.1f}%"

        )


        # ==================================
        # BINARY SMOKE DETECTION
        # ==================================

        smoke_detected = (
            latest["Smoke"] >= SMOKE_THRESHOLD
        )

        if smoke_detected:

            st.error("SMOKE DETECTED")

        else:

            st.success("NO SMOKE")


        # ==================================
        # SENSOR-BASED FIRE RISK
        # ==================================

        col1, col2 = st.columns(2)

        col1.metric(

            "Fire Risk Score",

            f"{latest['Fire Risk']:.1f}/100"

        )

        col2.metric(

            "Alert Level",

            latest["Risk Level"]

        )

        st.progress(

            max(
                0.0,
                min(1.0, latest["Fire Risk"] / 100)
            )

        )

        risk_level = latest["Risk Level"]

        if risk_level == "CRITICAL":

            st.error(
                "Critical fire risk — "
                "Immediate verification required."
            )

        elif risk_level == "HIGH":

            st.error(
                "High fire risk — "
                "Verify the sensor location."
            )

        elif risk_level == "MODERATE":

            st.warning(
                "Moderate fire risk — "
                "Increase monitoring."
            )

        st.caption(

            f"Last received: {latest['Timestamp']} | "
            f"Topic: {latest['Topic']}"

        )


    # ======================================
    # MQTT SENSOR HISTORY
    # ======================================

    if history:

        history_df = pd.DataFrame(history)

        # Convert smoke readings into binary status

        history_df["Smoke Detection"] = (
            history_df["Smoke"].apply(
                lambda value:
                "SMOKE DETECTED"
                if value >= SMOKE_THRESHOLD
                else "NO SMOKE"
            )
        )

        # Remove numerical smoke values from display

        display_df = history_df.drop(
            columns=["Smoke"],
            errors="ignore"
        )

        st.caption(
            f"Stored sensor readings: {len(display_df)}"
        )


        # ==================================
        # COLLAPSIBLE HISTORY SECTION
        # ==================================

        with st.expander("Received Sensor History"):

            if len(history_df) >= 2:

                fig = px.line(

                    history_df,

                    x="Timestamp",

                    y="Fire Risk",

                    markers=True,

                    title="Sensor-Based Fire Risk Trend",

                    hover_data=["Risk Level"]

                )

                fig.update_traces(
                    line_color="#E76F51"
                )

                fig.update_yaxes(
                    range=[0, 100]
                )

                fig.update_layout(
                    height=300
                )

                st.plotly_chart(

                    fig,

                    width="stretch",

                    key="phase28_risk_chart"

                )

            st.dataframe(

                display_df.tail(20),

                width="stretch",

                hide_index=True

            )

            st.download_button(

                label="Download MQTT Sensor Data",

                data=display_df.to_csv(index=False),

                file_name="mqtt_sensor_data.csv",

                mime="text/csv",

                key="phase28_download"

            )