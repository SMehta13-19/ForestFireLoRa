import streamlit as st
import pandas as pd
import math

from fire_prediction import predict_fire_risk


# ==========================================
# CONFIGURATION
# ==========================================

SMOKE_THRESHOLD = 250
MAX_HISTORY = 100


# ==========================================
# FIRE RISK CLASSIFICATION
# ==========================================

def classify_fire_risk(probability):

    if probability >= 75:

        return "CRITICAL"

    elif probability >= 50:

        return "HIGH"

    elif probability >= 25:

        return "MODERATE"

    else:

        return "LOW"


# ==========================================
# LIVE MQTT MACHINE LEARNING PREDICTION
# ==========================================

def display_phase35():

    # ======================================
    # CHECK MQTT RECEIVER
    # ======================================

    receiver = st.session_state.get(
        "phase28_receiver"
    )

    if receiver is None:

        return


    # ======================================
    # RETRIEVE LATEST SENSOR READING
    # ======================================

    with receiver.lock:

        latest = receiver.latest_data.copy()

        connected = receiver.connected


    # Hide section when MQTT data is unavailable

    if not connected or not latest:

        return


    # ======================================
    # VALIDATE SENSOR DATA
    # ======================================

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

        if not all(

            math.isfinite(value)

            for value in [

                temperature,

                humidity,

                smoke,

                vegetation

            ]

        ):

            raise ValueError(
                "Invalid environmental sensor readings."
            )

    except (KeyError, TypeError, ValueError) as error:

        st.error(
            f"Sensor data validation failed: {error}"
        )

        return


    # ======================================
    # INTERNAL SMOKE DETECTION
    # ======================================

    smoke_detected = smoke >= SMOKE_THRESHOLD

    smoke_status = (

        "SMOKE DETECTED"

        if smoke_detected

        else "NO SMOKE"

    )


    # ======================================
    # LIVE PREDICTION SECTION
    # ======================================

    st.subheader("Live Machine Learning Prediction")


    # ======================================
    # UNIQUE SENSOR READING SIGNATURE
    # ======================================

    sensor_signature = (

        latest.get("Timestamp"),

        latest.get("Topic"),

        temperature,

        humidity,

        smoke,

        vegetation

    )


    # ======================================
    # MACHINE LEARNING PREDICTION
    # ======================================

    try:

        cached_prediction = st.session_state.get(

            "mqtt_prediction_cache",

            {}

        )

        # Reuse prediction when the reading has not changed

        if (

            cached_prediction.get("signature")

            == sensor_signature

        ):

            status = cached_prediction["status"]

            probability = cached_prediction["probability"]

        else:

            status, probability, prediction = (

                predict_fire_risk(

                    temperature,

                    humidity,

                    smoke,

                    vegetation

                )

            )

            probability = float(probability)

            if not math.isfinite(probability):

                raise ValueError(
                    "Invalid model probability."
                )

            if not 0 <= probability <= 100:

                raise ValueError(
                    "Model probability must be between 0 and 100."
                )

            st.session_state.mqtt_prediction_cache = {

                "signature": sensor_signature,

                "status": str(status),

                "probability": probability

            }


        # ==================================
        # MACHINE LEARNING RISK LEVEL
        # ==================================

        model_risk = classify_fire_risk(

            probability

        )

        final_risk = model_risk


        # ==================================
        # INDEPENDENT SMOKE SAFETY OVERRIDE
        # ==================================

        if smoke_detected and final_risk in (

            "LOW",

            "MODERATE"

        ):

            final_risk = "HIGH"


        # ==================================
        # PREDICTION HISTORY INITIALIZATION
        # ==================================

        if "mqtt_history" not in st.session_state:

            st.session_state.mqtt_history = list(

                st.session_state.get(

                    "mqtt_ai_history",

                    []

                )

            )


        # ==================================
        # PREVENT DUPLICATE HISTORY RECORDS
        # ==================================

        if (

            st.session_state.get(

                "last_mqtt_ai_signature"

            )

            != sensor_signature

        ):

            reading_time = latest.get(

                "Timestamp"

            )

            if reading_time is None:

                reading_time = pd.Timestamp.now()

            current_record = {

                "Time": pd.Timestamp(reading_time),

                "Temperature": temperature,

                "Humidity": humidity,

                "Smoke": smoke,

                "Smoke Detection": smoke_status,

                "Leaf Density": vegetation,

                "Fire Probability": probability,

                "ML Risk Level": model_risk,

                "Risk Level": final_risk

            }

            history = st.session_state.mqtt_history

            history.append(current_record)

            st.session_state.mqtt_history = (

                history[-MAX_HISTORY:]

            )

            st.session_state.last_mqtt_ai_signature = (

                sensor_signature

            )


        # ==================================
        # MAINTAIN LEGACY HISTORY COMPATIBILITY
        # ==================================

        st.session_state.mqtt_ai_history = (

            st.session_state.mqtt_history

        )


        # ==================================
        # COMPACT PREDICTION RESULTS
        # ==================================

        col1, col2, col3 = st.columns(3)

        col1.metric(

            "ML Fire Probability",

            f"{probability:.2f}%"

        )

        col2.metric(

            "ML Risk Level",

            model_risk

        )

        col3.metric(

            "Final Alert Level",

            final_risk

        )

        st.progress(

            probability / 100

        )


        # ==================================
        # FIRE ALERT DISPLAY
        # ==================================

        if final_risk == "CRITICAL":

            st.error(

                "CRITICAL RISK — "
                "Immediate field verification required."

            )

        elif smoke_detected:

            st.error(

                "SMOKE DETECTED — "
                "High-priority verification required."

            )

        elif final_risk == "HIGH":

            st.warning(

                "HIGH RISK — "
                "Verify environmental conditions."

            )

        elif final_risk == "MODERATE":

            st.warning(

                "MODERATE RISK — "
                "Continue monitoring."

            )

        else:

            st.success(

                "LOW RISK — "
                "No elevated risk indicated by the model."

            )


        # ==================================
        # EXPLAIN SMOKE SAFETY OVERRIDE
        # ==================================

        if final_risk != model_risk:

            st.caption(

                "The final alert level was increased "
                "because smoke was detected independently "
                "of the Machine Learning prediction."

            )


        # ==================================
        # PREDICTION INFORMATION
        # ==================================

        st.caption(

            f"Source: {latest.get('Topic', 'MQTT')} | "

            f"Reading time: "
            f"{latest.get('Timestamp', 'Unavailable')}"

        )

        st.caption(

            "Model trained using synthetic data. "
            "Fire probability is not a validated "
            "real-world probability of fire."

        )


    # ======================================
    # PREDICTION ERROR HANDLING
    # ======================================

    except Exception as error:

        st.error(

            f"Machine Learning prediction failed: {error}"

        )

        # Smoke warnings must remain functional
        # even when the prediction model fails.

        if smoke_detected:

            st.error(

                "SMOKE DETECTED — "
                "Verify the sensor location immediately."

            )