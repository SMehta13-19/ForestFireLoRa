import streamlit as st
import random
import json
import time
import threading

import paho.mqtt.client as mqtt


# ==========================================
# CONFIGURATION
# ==========================================

SMOKE_THRESHOLD = 250
SENSOR_ID = "forest_node_01"


# ==========================================
# MQTT SENSOR PUBLISHER
# ==========================================

class ForestMQTTPublisher:

    def __init__(self):

        self.client = None
        self.running = False
        self.connected = False

        self.thread = None
        self.lock = threading.Lock()
        self.stop_event = threading.Event()

        self.latest_reading = {}

        self.messages_sent = 0
        self.failed_messages = 0

        self.status = "Stopped"


    # ======================================
    # MQTT CONNECTION CALLBACK
    # ======================================

    def on_connect(
        self,
        client,
        userdata,
        flags,
        reason_code,
        properties
    ):

        with self.lock:

            if not reason_code.is_failure:

                self.connected = True
                self.status = "Connected"

            else:

                self.connected = False
                self.status = "Connection failed"


    # ======================================
    # MQTT DISCONNECTION CALLBACK
    # ======================================

    def on_disconnect(
        self,
        client,
        userdata,
        disconnect_flags,
        reason_code,
        properties
    ):

        with self.lock:

            self.connected = False

            if self.running:

                self.status = "Disconnected — Reconnecting"

            else:

                self.status = "Stopped"


    # ======================================
    # GENERATE ENVIRONMENTAL SENSOR DATA
    # ======================================

    def generate_sensor_data(self):

        return {

            "temperature": round(
                random.uniform(25, 50), 2
            ),

            "humidity": round(
                random.uniform(20, 80), 2
            ),

            "smoke": round(
                random.uniform(0, 400), 2
            ),

            "vegetation": round(
                random.uniform(30, 90), 2
            ),

            "sensor_id": SENSOR_ID,

            "timestamp": time.strftime(
                "%Y-%m-%d %H:%M:%S"
            )

        }


    # ======================================
    # AUTOMATIC MQTT PUBLISHING
    # ======================================

    def publish_loop(self, topic, interval):

        while not self.stop_event.is_set():

            with self.lock:

                connected = self.connected
                client = self.client

            if connected and client is not None:

                sensor_data = self.generate_sensor_data()

                try:

                    result = client.publish(

                        topic,

                        json.dumps(sensor_data),

                        qos=0,

                        retain=False

                    )

                    with self.lock:

                        if result.rc == mqtt.MQTT_ERR_SUCCESS:

                            self.latest_reading = (
                                sensor_data.copy()
                            )

                            self.messages_sent += 1

                            self.status = "Publishing"

                        else:

                            self.failed_messages += 1

                            self.status = (
                                "Publish attempt failed"
                            )

                except Exception as error:

                    with self.lock:

                        self.failed_messages += 1

                        self.status = (
                            f"Publishing error: {error}"
                        )

            # Interruptible waiting period

            self.stop_event.wait(interval)


    # ======================================
    # START MQTT PUBLISHER
    # ======================================

    def start(
        self,
        broker,
        port,
        topic,
        interval
    ):

        if self.running:

            return

        if self.thread is not None:

            if self.thread.is_alive():

                self.status = (
                    "Previous publisher is still stopping"
                )

                return

        self.stop_event.clear()

        with self.lock:

            self.latest_reading = {}

            self.messages_sent = 0

            self.failed_messages = 0

            self.running = True

            self.connected = False

            self.status = "Connecting..."

        try:

            self.client = mqtt.Client(

                mqtt.CallbackAPIVersion.VERSION2

            )

            self.client.on_connect = self.on_connect

            self.client.on_disconnect = self.on_disconnect

            self.client.reconnect_delay_set(

                min_delay=1,

                max_delay=30

            )

            self.client.connect(

                broker,

                int(port),

                60

            )

            self.client.loop_start()

            self.thread = threading.Thread(

                target=self.publish_loop,

                args=(topic, interval),

                daemon=True

            )

            self.thread.start()

        except Exception as error:

            self.stop()

            with self.lock:

                self.status = (
                    f"Connection error: {error}"
                )


    # ======================================
    # STOP MQTT PUBLISHER
    # ======================================

    def stop(self):

        self.stop_event.set()

        with self.lock:

            self.running = False

        if self.thread is not None:

            if self.thread.is_alive():

                self.thread.join(timeout=3)

        if self.client is not None:

            try:

                self.client.disconnect()

                self.client.loop_stop()

            except Exception as error:

                print(

                    "Publisher disconnection error:",

                    error

                )

            finally:

                self.client = None

        with self.lock:

            self.connected = False

            self.status = "Stopped"


# ==========================================
# MQTT PUBLISHER DASHBOARD
# ==========================================

def display_phase29():

    # Initialize publisher

    if "phase29_publisher" not in st.session_state:

        st.session_state.phase29_publisher = (

            ForestMQTTPublisher()

        )

    publisher = st.session_state.phase29_publisher

    with publisher.lock:

        running = publisher.running


    # ======================================
    # COMPACT CONFIGURATION
    # ======================================

    col1, col2 = st.columns([3, 1])

    with col1:

        broker = st.text_input(

            "MQTT Broker",

            value="broker.hivemq.com",

            key="phase29_broker",

            disabled=running

        )

    with col2:

        port = st.number_input(

            "Port",

            min_value=1,

            max_value=65535,

            value=1883,

            key="phase29_port",

            disabled=running

        )

    topic = st.text_input(

        "Publishing Topic",

        value="forestfire/sensors/node01",

        key="phase29_topic",

        disabled=running

    )

    interval = st.slider(

        "Publishing Interval (seconds)",

        min_value=2,

        max_value=15,

        value=3,

        key="phase29_interval",

        disabled=running

    )


    # ======================================
    # PUBLISHER CONTROLS
    # ======================================

    col1, col2, col3 = st.columns(3)

    with col1:

        if st.button(

            "Start Simulation",

            key="phase29_start",

            disabled=running,

            width="stretch"

        ):

            if (

                not broker.strip()

                or not topic.strip()

                or "#" in topic

                or "+" in topic

            ):

                st.error(

                    "Enter a valid broker and publishing topic."

                )

            else:

                publisher.start(

                    broker.strip(),

                    port,

                    topic.strip(),

                    interval

                )

                st.rerun()

    with col2:

        if st.button(

            "Stop Simulation",

            key="phase29_stop",

            disabled=not running,

            width="stretch"

        ):

            publisher.stop()

            st.rerun()

    with col3:

        if st.button(

            "Refresh",

            key="phase29_refresh",

            width="stretch"

        ):

            st.rerun()


    # ======================================
    # RETRIEVE PUBLISHER STATUS
    # ======================================

    with publisher.lock:

        reading = publisher.latest_reading.copy()

        connected = publisher.connected

        running = publisher.running

        status = publisher.status

        count = publisher.messages_sent

        failed = publisher.failed_messages


    # ======================================
    # COMPACT STATUS DISPLAY
    # ======================================

    if status.startswith("Connection error"):

        st.error(status)

    elif status == "Connection failed":

        st.error(status)

    elif status.startswith("Publishing error"):

        st.error(status)

    elif status == "Publish attempt failed":

        st.warning(status)

    elif connected and running:

        st.success(

            "Publisher connected — Sensor simulation active."

        )

    elif running:

        st.info(

            f"Publisher status: {status}"

        )

    else:

        st.info("Sensor simulation stopped.")


    # ======================================
    # HIDE EMPTY SENSOR SECTIONS
    # ======================================

    if not reading:

        return


    # ======================================
    # LATEST SIMULATED SENSOR READING
    # ======================================

    st.subheader("Latest Simulated Reading")

    if not running or not connected:

        st.caption(

            "Displaying the last stored sensor reading."

        )

    col1, col2, col3 = st.columns(3)

    col1.metric(

        "Temperature",

        f"{reading['temperature']:.1f} °C"

    )

    col2.metric(

        "Humidity",

        f"{reading['humidity']:.1f}%"

    )

    col3.metric(

        "Vegetation",

        f"{reading['vegetation']:.1f}%"

    )


    # ======================================
    # BINARY SMOKE DETECTION
    # ======================================

    if reading["smoke"] >= SMOKE_THRESHOLD:

        st.error("SMOKE DETECTED")

    else:

        st.success("NO SMOKE")


    # ======================================
    # COMPACT SENSOR INFORMATION
    # ======================================

    st.caption(

        f"Sensor: {reading['sensor_id']} | "

        f"Last reading: {reading['timestamp']} | "

        f"Messages accepted: {count}"

    )

    if failed > 0:

        st.warning(

            f"Failed publishing attempts: {failed}"

        )

    st.caption(

        "Simulated sensor data. MQTT client acceptance "
        "does not confirm receiver-side delivery."

    )