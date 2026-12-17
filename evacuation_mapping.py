
import folium
import streamlit as st

def classify_fire_severity(probability):

    if probability < 25:
        return "LOW", "green", 200

    elif probability < 50:
        return "MODERATE", "yellow", 500

    elif probability < 75:
        return "HIGH", "orange", 1000

    else:
        return "CRITICAL", "red", 2000


def create_evacuation_map(latitude, longitude, severity, color, radius):

    evacuation_map = folium.Map(
        location=[latitude, longitude],
        zoom_start=13
    )

    # Fire incident marker
    folium.Marker(
        [latitude, longitude],
        popup=f"Fire Severity: {severity}",
        tooltip="Fire Incident",
        icon=folium.Icon(
            color="red",
            icon="fire",
            prefix="fa"
        )
    ).add_to(evacuation_map)

    # Evacuation danger zone
    folium.Circle(
        location=[latitude, longitude],
        radius=radius,
        color=color,
        fill=True,
        fill_color=color,
        fill_opacity=0.25,
        popup=f"{severity} Risk Zone"
    ).add_to(evacuation_map)

    # Monitoring center
    folium.Marker(
        [21.1900, 81.2840],
        popup="LoRa Monitoring Gateway",
        icon=folium.Icon(
            color="blue",
            icon="tower",
            prefix="fa"
        )
    ).add_to(evacuation_map)

    return evacuation_map


def display_evacuation_mapping():

    st.header("Fire Severity & Evacuation Zone Mapping")

    probability = st.slider(
        "Predicted Fire Probability (%)",
        min_value=0,
        max_value=100,
        value=60,
        key="evacuation_probability"
    )

    severity, color, radius = classify_fire_severity(
        probability
    )

    st.subheader(f"Fire Severity: {severity}")

    if severity == "LOW":
        st.success("Low risk. Continue routine monitoring.")

    elif severity == "MODERATE":
        st.warning("Moderate risk. Prepare emergency resources.")

    elif severity == "HIGH":
        st.warning("High risk. Alert nearby response teams.")

    else:
        st.error("CRITICAL! Immediate emergency response recommended.")

    st.metric(
        "Estimated Evacuation Zone Radius",
        f"{radius} meters"
    )

    if "fire_latitude" in st.session_state:
        latitude = st.session_state["fire_latitude"]
        longitude = st.session_state["fire_longitude"]

    else:
        latitude = 21.1900
        longitude = 81.2840

    evacuation_map = create_evacuation_map(
        latitude,
        longitude,
        severity,
        color,
        radius
    )

    from streamlit_folium import st_folium

    st.subheader("Evacuation Zone Map")

    st_folium(
        evacuation_map,
        width=700,
        height=450
    )

    st.info(
        "Evacuation radii are illustrative simulations, "
        "not validated emergency boundaries."
    )
