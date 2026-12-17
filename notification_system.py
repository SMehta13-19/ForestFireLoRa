import datetime
import math


# ==========================================
# INTERNAL SMOKE CONFIGURATION
# ==========================================

SMOKE_THRESHOLD = 250


# ==========================================
# AUTOMATIC FOREST FIRE NOTIFICATION SYSTEM
# ==========================================

def send_fire_alert(
    risk_level,
    probability,
    temperature,
    smoke
):

    # ======================================
    # NOTIFICATION TIMESTAMP
    # ======================================

    timestamp = datetime.datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    # ======================================
    # VALIDATE INPUT DATA
    # ======================================

    try:

        risk_level = str(risk_level).strip().upper()

        probability = float(probability)

        temperature = float(temperature)

        smoke = float(smoke)

        if not all(
            math.isfinite(value)
            for value in [
                probability,
                temperature,
                smoke
            ]
        ):

            raise ValueError("Non-finite sensor reading")

        if not 0 <= probability <= 100:

            raise ValueError("Invalid fire probability")

        if smoke < 0:

            raise ValueError("Invalid smoke reading")

    except (TypeError, ValueError):

        return "Notification failed: Invalid sensor data."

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
    # CRITICAL FOREST FIRE ALERT
    # ======================================

    if risk_level == "CRITICAL":

        message = (
            "CRITICAL FOREST FIRE ALERT!\n"
            f"Time: {timestamp}\n"
            "Alert Level: CRITICAL\n"
            f"ML Fire Probability: {probability:.2f}%\n"
            f"Temperature: {temperature:.1f}°C\n"
            f"Smoke Detection: {smoke_status}\n"
            "Immediate field verification required.\n"
            "Notify authorized forest monitoring personnel."
        )

    # ======================================
    # HIGH FIRE RISK WARNING
    # ======================================

    elif risk_level == "HIGH":

        message = (
            "HIGH FOREST FIRE RISK WARNING!\n"
            f"Time: {timestamp}\n"
            "Alert Level: HIGH\n"
            f"ML Fire Probability: {probability:.2f}%\n"
            f"Temperature: {temperature:.1f}°C\n"
            f"Smoke Detection: {smoke_status}\n"
            "Increase environmental monitoring.\n"
            "Verify the affected sensor location."
        )

    # ======================================
    # INDEPENDENT SMOKE DETECTION ALERT
    # ======================================

    elif smoke_detected:

        message = (
            "SMOKE DETECTION ALERT!\n"
            f"Time: {timestamp}\n"
            "Alert Level: HIGH\n"
            f"ML Fire Probability: {probability:.2f}%\n"
            f"Temperature: {temperature:.1f}°C\n"
            "Smoke Detection: SMOKE DETECTED\n"
            "Smoke detected independently of ML prediction.\n"
            "Immediate sensor location verification required."
        )

    # ======================================
    # NORMAL MONITORING CONDITIONS
    # ======================================

    else:

        return "No emergency notification required."

    # ======================================
    # GENERATE LOCAL CONSOLE NOTIFICATION
    # ======================================

    print("\n" + "=" * 55)

    print("FOREST FIRE EARLY WARNING SYSTEM")

    print("=" * 55)

    print(message)

    print("=" * 55)

    return message