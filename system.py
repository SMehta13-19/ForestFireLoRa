import streamlit as st
import pandas as pd
import math
import importlib


# ==========================================
# SOFTWARE MODULE AVAILABILITY CHECK
# ==========================================

def check_module(module_name, function_name):

    try:
        module = importlib.import_module(module_name)

        function = getattr(
            module, function_name, None
        )

        if callable(function):
            return "Available", "Function accessible"

        return "Unavailable", "Function missing"

    except Exception as error:
        return "Error", str(error)


# ==========================================
# SYSTEM HEALTH MONITOR
# ==========================================

def display_phase37():

    component_status = []

    receiver = st.session_state.get(
        "phase28_receiver"
    )

    publisher = st.session_state.get(
        "phase29_publisher"
    )

    latest = {}
    receiver_connected = False


    # ======================================
    # MQTT RECEIVER STATUS
    # ======================================

    if receiver is not None:

        with receiver.lock:
            latest = receiver.latest_data.copy()
            receiver_connected = receiver.connected
            receiver_status = receiver.status

        component_status.append({

            "Component": "MQTT Receiver",

            "Status": (
                "Connected"
                if receiver_connected
                else receiver_status
            ),

            "Details": "Sensor data reception"

        })

    else:

        component_status.append({

            "Component": "MQTT Receiver",

            "Status": "Not Initialized",

            "Details": "Receiver not started"

        })


    # ======================================
    # MQTT PUBLISHER STATUS
    # ======================================

    if publisher is not None:

        with publisher.lock:

            publisher_connected = publisher.connected

            publisher_running = publisher.running

            publisher_status = publisher.status

        component_status.append({

            "Component": "MQTT Publisher",

            "Status": (

                "Active"

                if publisher_connected
                and publisher_running

                else publisher_status

            ),

            "Details": "Simulated sensor publishing"

        })

    else:

        component_status.append({

            "Component": "MQTT Publisher",

            "Status": "Not Initialized",

            "Details": "Publisher not started"

        })


    # ======================================
    # SENSOR DATA VALIDATION
    # ======================================

    valid_sensor_data = False

    if latest:

        try:

            temperature = float(
                latest["Temperature"]
            )

            humidity = float(
                latest["Humidity"]
            )

            smoke = float(
                latest["Smoke"]
            )

            vegetation = float(
                latest["Vegetation"]
            )

            valid_sensor_data = (

                all(

                    math.isfinite(value)

                    for value in [

                        temperature,
                        humidity,
                        smoke,
                        vegetation

                    ]

                )

                and 10 <= temperature <= 60

                and 0 <= humidity <= 100

                and 0 <= smoke <= 500

                and 0 <= vegetation <= 100

            )

        except (KeyError, TypeError, ValueError):

            valid_sensor_data = False


    if valid_sensor_data and receiver_connected:

        sensor_status = "Available"

        sensor_details = "Valid MQTT reading received"

    elif valid_sensor_data:

        sensor_status = "Stored Data"

        sensor_details = "Receiver disconnected"

    elif latest:

        sensor_status = "Invalid Data"

        sensor_details = "Sensor validation failed"

    else:

        sensor_status = "Waiting"

        sensor_details = "No sensor readings received"


    component_status.append({

        "Component": "Sensor Data",

        "Status": sensor_status,

        "Details": sensor_details

    })


    # ======================================
    # MACHINE LEARNING MODULE
    # ======================================

    ml_status, ml_details = check_module(

        "fire_prediction",

        "predict_fire_risk"

    )

    component_status.append({

        "Component": "ML Prediction Module",

        "Status": ml_status,

        "Details": ml_details

    })


    # ======================================
    # LIVE MODEL PREDICTION STATUS
    # ======================================

    prediction_cache = st.session_state.get(

        "mqtt_prediction_cache",

        {}

    )

    current_prediction_available = False

    if valid_sensor_data and receiver_connected:

        sensor_signature = (

            latest.get("Timestamp"),

            latest.get("Topic"),

            temperature,

            humidity,

            smoke,

            vegetation

        )

        current_prediction_available = (

            prediction_cache.get("signature")

            == sensor_signature

            and "probability" in prediction_cache

        )


    component_status.append({

        "Component": "Live ML Prediction",

        "Status": (

            "Available"

            if current_prediction_available

            else "Waiting"

        ),

        "Details": (

            "Prediction available for latest reading"

            if current_prediction_available

            else "No current prediction verified"

        )

    })


    # ======================================
    # SMOKE DETECTION MODULE
    # ======================================

    component_status.append({

        "Component": "Smoke Detection",

        "Status": (

            "Data Available"

            if valid_sensor_data
            and receiver_connected

            else "Waiting"

        ),

        "Details": (

            "Threshold evaluation input available"

            if valid_sensor_data
            and receiver_connected

            else "Awaiting valid live sensor data"

        )

    })


    # ======================================
    # NOTIFICATION MODULE
    # ======================================

    notification_status, notification_details = (

        check_module(

            "notification_system",

            "send_fire_alert"

        )

    )

    component_status.append({

        "Component": "Notification Module",

        "Status": notification_status,

        "Details": notification_details

    })


    # ======================================
    # LORA SIMULATION MODULE
    # ======================================

    link_status, link_details = check_module(

        "lora_simulator",

        "calculate_link"

    )

    range_status, range_details = check_module(

        "lora_simulator",

        "estimate_range"

    )

    lora_available = (

        link_status == "Available"

        and range_status == "Available"

    )

    component_status.append({

        "Component": "LoRa Simulation",

        "Status": (

            "Available"

            if lora_available

            else "Check Required"

        ),

        "Details": (

            "Link and range functions accessible"

            if lora_available

            else f"{link_details}; {range_details}"

        )

    })


    # ======================================
    # COMPACT SYSTEM STATUS TABLE
    # ======================================

    status_df = pd.DataFrame(

        component_status

    )

    st.dataframe(

        status_df,

        width="stretch",

        hide_index=True,

        height=320

    )


    # ======================================
    # LAST RECEIVED SENSOR READING
    # ======================================

    if latest:

        st.caption(

            f"Last received reading: "

            f"{latest.get('Timestamp', 'Unknown')}"

        )


    # ======================================
    # MANUAL STATUS REFRESH
    # ======================================

    if st.button(

        "Refresh System Status",

        key="phase37_refresh_status"

    ):

        st.rerun()


    # ======================================
    # SYSTEM LIMITATIONS
    # ======================================

    st.caption(

        "Status checks reflect software availability, "

        "MQTT connection state and received data. "

        "They do not verify physical hardware, "

        "notification delivery or measured LoRa performance."

    )