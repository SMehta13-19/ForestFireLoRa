import math


# ==========================================
# LORA RADIO CONFIGURATION
# ==========================================

FREQUENCY_MHZ = 433

TX_POWER_DBM = 14

TX_ANTENNA_GAIN_DBI = 2

RX_ANTENNA_GAIN_DBI = 2

SYSTEM_LOSSES_DB = 2

MAX_RANGE_KM = 30

FADE_MARGIN_DB = 10


# ==========================================
# RECEIVER SENSITIVITY AT 125 kHz
# ==========================================

SENSITIVITY_TABLE = {
    7: -123,
    8: -126,
    9: -129,
    10: -132,
    11: -134,
    12: -137
}


# ==========================================
# ENVIRONMENTAL PATH LOSS PARAMETERS
# ==========================================

ENVIRONMENT_PARAMETERS = {

    "Open Ground": {
        "exponent": 2.0,
        "loss": 0
    },

    "Light Forest": {
        "exponent": 2.4,
        "loss": 5
    },

    "Dense Forest": {
        "exponent": 2.8,
        "loss": 12
    },

    "Mountain Blockage": {
        "exponent": 3.2,
        "loss": 25
    }

}


# ==========================================
# VALIDATE LORA PARAMETERS
# ==========================================

def validate_parameters(
    spreading_factor,
    bandwidth_khz,
    coding_rate,
    environment
):

    if spreading_factor not in SENSITIVITY_TABLE:
        raise ValueError(
            "Spreading factor must be between 7 and 12."
        )

    if bandwidth_khz not in (125, 250, 500):
        raise ValueError(
            "Bandwidth must be 125, 250 or 500 kHz."
        )

    if coding_rate not in (5, 6, 7, 8):
        raise ValueError(
            "Coding rate must be between 5 and 8."
        )

    if environment.strip() not in ENVIRONMENT_PARAMETERS:
        raise ValueError(
            "Unsupported environmental condition."
        )


# ==========================================
# RECEIVER SENSITIVITY CALCULATION
# ==========================================

def calculate_sensitivity(
    spreading_factor,
    bandwidth_khz
):

    if spreading_factor not in SENSITIVITY_TABLE:
        raise ValueError("Invalid spreading factor.")

    if bandwidth_khz <= 0:
        raise ValueError("Bandwidth must be positive.")

    sensitivity = SENSITIVITY_TABLE[spreading_factor]

    bandwidth_adjustment = (
        10 * math.log10(bandwidth_khz / 125)
    )

    return sensitivity + bandwidth_adjustment


# ==========================================
# FREE-SPACE PATH LOSS
# ==========================================

def calculate_fspl(
    distance_km,
    frequency_mhz=FREQUENCY_MHZ
):

    if not math.isfinite(distance_km) or distance_km <= 0:
        raise ValueError("Distance must be positive and finite.")

    if not math.isfinite(frequency_mhz) or frequency_mhz <= 0:
        raise ValueError("Frequency must be positive and finite.")

    return (
        32.44
        + 20 * math.log10(distance_km)
        + 20 * math.log10(frequency_mhz)
    )


# ==========================================
# ENVIRONMENTAL PATH LOSS
# ==========================================

def calculate_path_loss(
    distance_km,
    environment,
    frequency_mhz=FREQUENCY_MHZ
):

    if not math.isfinite(distance_km) or distance_km <= 0:
        raise ValueError("Distance must be positive and finite.")

    environment = environment.strip()

    if environment not in ENVIRONMENT_PARAMETERS:
        raise ValueError("Unsupported environment.")

    parameters = ENVIRONMENT_PARAMETERS[environment]

    path_loss_exponent = parameters["exponent"]
    obstruction_loss = parameters["loss"]

    # Reference distance: 1 km

    reference_distance = 1.0

    reference_loss = calculate_fspl(
        reference_distance,
        frequency_mhz
    )

    # Log-distance path loss model

    path_loss = (
        reference_loss
        + 10 * path_loss_exponent
        * math.log10(distance_km / reference_distance)
        + obstruction_loss
    )

    return path_loss


# ==========================================
# LORA TRANSMISSION AIRTIME
# ==========================================

def calculate_time_on_air(
    spreading_factor,
    bandwidth_khz,
    coding_rate,
    payload_bytes=32,
    preamble_symbols=8
):

    if spreading_factor not in SENSITIVITY_TABLE:
        raise ValueError("Invalid spreading factor.")

    if bandwidth_khz not in (125, 250, 500):
        raise ValueError("Invalid bandwidth.")

    if coding_rate not in (5, 6, 7, 8):
        raise ValueError("Invalid coding rate.")

    if not isinstance(payload_bytes, int) or not 0 <= payload_bytes <= 255:
        raise ValueError("Invalid payload size.")

    if preamble_symbols < 0:
        raise ValueError("Invalid preamble length.")

    bandwidth_hz = bandwidth_khz * 1000

    symbol_duration = (
        2 ** spreading_factor
    ) / bandwidth_hz

    # Low data rate optimization

    de = 1 if symbol_duration > 0.016 else 0

    # Explicit header and enabled CRC

    ih = 0
    crc = 1

    preamble_duration = (
        preamble_symbols + 4.25
    ) * symbol_duration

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

    payload_symbols = (
        8 + max(
            math.ceil(numerator / denominator)
            * coding_rate,
            0
        )
    )

    payload_duration = (
        payload_symbols * symbol_duration
    )

    total_airtime = (
        preamble_duration + payload_duration
    )

    # Convert seconds to milliseconds

    return round(total_airtime * 1000, 3)


# ==========================================
# ESTIMATED PACKET DELIVERY
# ==========================================

def estimate_packet_delivery(
    link_margin,
    coding_rate
):

    # Illustrative heuristic, not measured PDR

    if link_margin >= 15:
        delivery = 99.0

    elif link_margin >= 10:
        delivery = 95.0

    elif link_margin >= 5:
        delivery = 85.0

    elif link_margin >= 0:
        delivery = 65.0

    else:
        delivery = max(
            5.0,
            65.0 + link_margin * 3
        )

    # Illustrative coding-rate adjustment

    delivery += (coding_rate - 5) * 0.5

    return min(
        99.0,
        max(1.0, delivery)
    )


# ==========================================
# LORA LINK PERFORMANCE CALCULATION
# ==========================================

def calculate_link(
    distance_km,
    spreading_factor,
    bandwidth_khz,
    coding_rate,
    environment
):

    validate_parameters(
        spreading_factor,
        bandwidth_khz,
        coding_rate,
        environment
    )

    # Receiver sensitivity

    sensitivity = calculate_sensitivity(
        spreading_factor,
        bandwidth_khz
    )

    # Environmental path loss

    path_loss = calculate_path_loss(
        distance_km,
        environment
    )

    # Received signal strength

    rssi = (
        TX_POWER_DBM
        + TX_ANTENNA_GAIN_DBI
        + RX_ANTENNA_GAIN_DBI
        - SYSTEM_LOSSES_DB
        - path_loss
    )

    # Link margin

    link_margin = rssi - sensitivity

    # Estimated packet delivery

    delivery = estimate_packet_delivery(
        link_margin,
        coding_rate
    )

    packet_loss = 100 - delivery

    # Transmission airtime

    airtime = calculate_time_on_air(
        spreading_factor,
        bandwidth_khz,
        coding_rate
    )

    # Link classification

    if link_margin >= 15:
        link_status = "STRONG"

    elif link_margin >= FADE_MARGIN_DB:
        link_status = "GOOD"

    elif link_margin >= 0:
        link_status = "MARGINAL"

    else:
        link_status = "UNRELIABLE"

    return {

        "RSSI": round(rssi, 2),

        "Sensitivity": round(sensitivity, 2),

        "Link Margin": round(link_margin, 2),

        "Packet Delivery": round(delivery, 1),

        "Packet Loss": round(packet_loss, 1),

        "Path Loss": round(path_loss, 2),

        "Time on Air": airtime,

        "Link Status": link_status

    }


# ==========================================
# MAXIMUM LORA RANGE ESTIMATION
# ==========================================

def estimate_range(
    spreading_factor,
    bandwidth_khz,
    coding_rate,
    environment,
    capped=True
):
    validate_parameters(
        spreading_factor,
        bandwidth_khz,
        coding_rate,
        environment
    )

    environment = environment.strip()
    parameters = ENVIRONMENT_PARAMETERS[environment]

    path_loss_exponent = parameters["exponent"]
    obstruction_loss = parameters["loss"]

    sensitivity = calculate_sensitivity(
        spreading_factor,
        bandwidth_khz
    )

    reference_loss = calculate_fspl(
        1.0,
        FREQUENCY_MHZ
    )

    maximum_path_loss = (
        TX_POWER_DBM
        + TX_ANTENNA_GAIN_DBI
        + RX_ANTENNA_GAIN_DBI
        - SYSTEM_LOSSES_DB
        - sensitivity
        - FADE_MARGIN_DB
    )

    exponent = (
        maximum_path_loss
        - reference_loss
        - obstruction_loss
    ) / (10 * path_loss_exponent)

    maximum_range = 10 ** exponent

    if capped:
        maximum_range = min(
            maximum_range,
            MAX_RANGE_KM
        )

    return round(maximum_range, 2)

# ==========================================
# BASELINE VS OPTIMIZED LORA COMPARISON
# ==========================================

def compare_configurations(
    distance_km,
    bandwidth_khz,
    coding_rate,
    environment
):
    baseline_sf = 7
    optimized_sf = 12

    baseline = calculate_link(
        distance_km,
        baseline_sf,
        bandwidth_khz,
        coding_rate,
        environment
    )

    optimized = calculate_link(
        distance_km,
        optimized_sf,
        bandwidth_khz,
        coding_rate,
        environment
    )

    baseline_range = estimate_range(
        baseline_sf,
        bandwidth_khz,
        coding_rate,
        environment,
        capped=False
    )

    optimized_range = estimate_range(
        optimized_sf,
        bandwidth_khz,
        coding_rate,
        environment,
        capped=False
    )

    range_improvement = (
        (optimized_range - baseline_range)
        / baseline_range
    ) * 100 if baseline_range > 0 else None

    margin_improvement = (
        optimized["Link Margin"]
        - baseline["Link Margin"]
    )

    delivery_improvement = (
        optimized["Packet Delivery"]
        - baseline["Packet Delivery"]
    )

    airtime_multiplier = (
        optimized["Time on Air"]
        / baseline["Time on Air"]
    )

    return {
        "Baseline SF": baseline_sf,
        "Optimized SF": optimized_sf,

        "Baseline Range": baseline_range,
        "Optimized Range": optimized_range,

        "Range Improvement (%)": (
            round(range_improvement, 2)
            if range_improvement is not None
            else None
        ),

        "Link Margin Improvement (dB)": round(
            margin_improvement, 2
        ),

        "Packet Delivery Improvement (pp)": round(
            delivery_improvement, 2
        ),

        "Airtime Multiplier": round(
            airtime_multiplier, 2
        ),

        "Baseline": baseline,
        "Optimized": optimized
    }
