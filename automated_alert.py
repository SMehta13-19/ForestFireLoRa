import streamlit as st
import pandas as pd
import math

from fire_prediction import predict_fire_risk
from notification_system import send_fire_alert


# ==========================================
# CONFIGURATION
# ==========================================

SMOKE_THRESHOLD = 250
MAX_ALERT_HISTORY = 100


# ==========================================
# AUTOMATED FIRE ALERT SYSTEM
# ==========================================

def display_phase36():

    # ======================================
    # CHECK MQTT RECEIVER
    # ======================================

    receiver = st.session_state.get(
        "phase28_receiver"
    )

    if receiver is None:
        return


    # ======================================
    # RETRIEVE LATEST SENSOR DATA
    # ======================================

    with receiver.lock:

        latest = receiver.latest_data.copy()

        connected = receiver.connected

    # Hide section when no live data exists

    if not connected or not latest:
        return


    # ======================================
    # VALIDATE SENSOR READINGS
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
                "Invalid sensor readings."
            )

    except (KeyError, TypeError, ValueError) as error:

        st.error(
            f"Alert processing error: {error}"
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
    # COMPACT ALERT CONFIGURATION
    # ======================================

    enable_auto_alerts = st.toggle(

        "Enable Automatic Fire Alerts",

        value=True,

        key="phase36_auto_alerts"

    )


    # ======================================
    # INITIALIZE ALERT HISTORY
    # ======================================

    if "phase36_alert_history" not in st.session_state:

        st.session_state.phase36_alert_history = []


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

    reading_timestamp = str(

        latest.get("Timestamp", pd.Timestamp.now())

    )


    # ======================================
    # REUSE MACHINE LEARNING PREDICTION
    # ======================================

    probability = None

    prediction_error = None

    try:

        cached_prediction = st.session_state.get(

            "mqtt_prediction_cache",

            {}

        )

        if (

            cached_prediction.get("signature")

            == sensor_signature

        ):

            probability = float(

                cached_prediction["probability"]

            )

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

        if (

            not math.isfinite(probability)

            or not 0 <= probability <= 100

        ):

            raise ValueError(

                "Invalid model probability."

            )

    except Exception as error:

        probability = None

        prediction_error = str(error)


    # ======================================
    # DETERMINE ALERT LEVEL
    # ======================================

    if probability is None:

        alert_level = "UNKNOWN"

    elif probability >= 75:

        alert_level = "CRITICAL"

    elif probability >= 50:

        alert_level = "HIGH"

    elif probability >= 25:

        alert_level = "MODERATE"

    else:

        alert_level = "LOW"


    # ======================================
    # INDEPENDENT SMOKE ALERT
    # ======================================

    if smoke_detected and alert_level in (

        "LOW",

        "MODERATE",

        "UNKNOWN"

    ):

        alert_level = "HIGH"


    # ======================================
    # CHECK WHETHER ALERT IS REQUIRED
    # ======================================

    alert_required = (

        alert_level in ["HIGH", "CRITICAL"]

        or smoke_detected

    )

    is_new_reading = (

        st.session_state.get(

            "phase36_last_processed_signature"

        )

        != sensor_signature

    )


    # ======================================
    # GENERATE AUTOMATIC ALERT
    # ======================================

    if (

        enable_auto_alerts

        and is_new_reading

        and alert_required

    ):

        try:

            if probability is not None:

                send_fire_alert(

                    alert_level,

                    probability,

                    temperature,

                    smoke

                )

                notification_status = (

                    "Local notification function executed"

                )

            else:

                # Smoke alert remains available even
                # when model prediction is unavailable.

                print(

                    "SMOKE ALERT: Smoke detected. "

                    "Model prediction unavailable. "

                    "Field verification required."

                )

                notification_status = (

                    "Local smoke alert generated"

                )


            # ==============================
            # STORE ALERT RECORD
            # ==============================

            alert_record = {

                "Timestamp": reading_timestamp,

                "Alert Level": alert_level,

                "Fire Probability (%)": (

                    round(probability, 2)

                    if probability is not None

                    else None

                ),

                "Temperature (°C)": temperature,

                "Humidity (%)": humidity,

                "Smoke Detection": smoke_status,

                "Notification Status": notification_status

            }

            history = st.session_state.phase36_alert_history

            history.insert(

                0,

                alert_record

            )

            st.session_state.phase36_alert_history = (

                history[:MAX_ALERT_HISTORY]

            )


            # ==============================
            # PREVENT DUPLICATE ALERTS
            # ==============================

            st.session_state.phase36_last_processed_signature = (

                sensor_signature

            )

            st.session_state.phase36_last_processed_timestamp = (

                reading_timestamp

            )

            st.caption(

                "Automatic alert recorded successfully."

            )

        except Exception as error:

            st.error(

                f"Notification processing failed: {error}"

            )


    # ======================================
    # MARK NORMAL READINGS AS PROCESSED
    # ======================================

    elif (

        enable_auto_alerts

        and is_new_reading

        and not alert_required

        and prediction_error is None

    ):

        st.session_state.phase36_last_processed_signature = (

            sensor_signature

        )

        st.session_state.phase36_last_processed_timestamp = (

            reading_timestamp

        )


    # ======================================
    # PREDICTION FAILURE HANDLING
    # ======================================

    if prediction_error is not None:

        st.warning(

            "Model prediction unavailable. "

            "Independent smoke detection remains active."

        )


    # ======================================
    # HIDE EMPTY ALERT HISTORY
    # ======================================

    if not st.session_state.phase36_alert_history:

        return


    # ======================================
    # AUTOMATIC ALERT HISTORY
    # ======================================

    alert_df = pd.DataFrame(

        st.session_state.phase36_alert_history

    )


    # ======================================
    # REMOVE LEGACY NUMERICAL SMOKE VALUES
    # ======================================

    if "Smoke" in alert_df.columns:

        legacy_smoke = pd.to_numeric(

            alert_df["Smoke"],

            errors="coerce"

        )

        legacy_status = legacy_smoke.map(

            lambda value:

            "UNKNOWN"

            if pd.isna(value)

            else (

                "SMOKE DETECTED"

                if value >= SMOKE_THRESHOLD

                else "NO SMOKE"

            )

        )

        if "Smoke Detection" not in alert_df.columns:

            alert_df["Smoke Detection"] = legacy_status

        else:

            alert_df["Smoke Detection"] = (

                alert_df["Smoke Detection"]

                .fillna(legacy_status)

            )

        alert_df = alert_df.drop(

            columns=["Smoke"]

        )


    # ======================================
    # COMPACT ALERT HISTORY DISPLAY
    # ======================================

    with st.expander(

        f"Automatic Alert History ({len(alert_df)})",

        expanded=False

    ):

        col1, col2 = st.columns(2)

        critical_count = int(

            (

                alert_df["Alert Level"]

                == "CRITICAL"

            ).sum()

        )

        high_count = int(

            (

                alert_df["Alert Level"]

                == "HIGH"

            ).sum()

        )

        col1.metric(

            "Critical Alerts",

            critical_count

        )

        col2.metric(

            "High Risk Alerts",

            high_count

        )

        st.dataframe(

            alert_df,

            width="stretch",

            hide_index=True

        )


        # ==================================
        # DOWNLOAD AND CLEAR ALERT HISTORY
        # ==================================

        col1, col2 = st.columns(2)

        with col1:

            st.download_button(

                label="Download Alert Report",

                data=alert_df.to_csv(index=False),

                file_name="automatic_fire_alerts.csv",

                mime="text/csv",

                key="phase36_download_alerts"

            )

        with col2:

            if st.button(

                "Clear Alert History",

                key="phase36_clear_alerts"

            ):

                st.session_state.phase36_alert_history = []

                st.rerun()

        st.caption(

            "Alerts are stored for the current session. "

            "Notifications are local software events, "

            "not confirmed emergency service communications."

        )