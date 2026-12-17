import random
import math
import folium
import streamlit as st

from streamlit_folium import st_folium


# ==========================================
# FOREST MONITORING LOCATION
# Durg, Chhattisgarh
# ==========================================

FOREST_LAT = 21.1900
FOREST_LON = 81.2840


# ==========================================
# SIMULATED GPS LOCATION
# ==========================================

def generate_fire_location():

    latitude = FOREST_LAT + random.uniform(
        -0.02, 0.02
    )

    longitude = FOREST_LON + random.uniform(
        -0.02, 0.02
    )

    return latitude, longitude


# ==========================================
# GPS DISTANCE CALCULATION
# Haversine Formula
# ==========================================

def calculate_distance(lat1, lon1, lat2, lon2):

    earth_radius = 6371.0

    lat1 = math.radians(lat1)
    lon1 = math.radians(lon1)

    lat2 = math.radians(lat2)
    lon2 = math.radians(lon2)

    delta_lat = lat2 - lat1

    delta_lon = lon2 - lon1

    a = (

        math.sin(delta_lat / 2) ** 2

        + math.cos(lat1)

        * math.cos(lat2)

        * math.sin(delta_lon / 2) ** 2

    )

    a = max(0.0, min(1.0, a))

    c = 2 * math.atan2(

        math.sqrt(a),

        math.sqrt(1 - a)

    )

    distance = earth_radius * c

    return distance


# ==========================================
# INTERACTIVE FOREST FIRE MAP
# ==========================================

def create_fire_map(latitude, longitude):

    distance = calculate_distance(

        FOREST_LAT,

        FOREST_LON,

        latitude,

        longitude

    )

    fire_map = folium.Map(

        location=[latitude, longitude],

        zoom_start=14,

        control_scale=True

    )

    # Simulated forest fire incident
    folium.Marker(

        location=[latitude, longitude],

        popup="Simulated Forest Fire Incident",

        tooltip="Simulated Fire Location",

        icon=folium.Icon(

            color="red",

            icon="fire",

            prefix="fa"

        )

    ).add_to(fire_map)

    # LoRa gateway location
    folium.Marker(

        location=[FOREST_LAT, FOREST_LON],

        popup="Forest Monitoring Center - LoRa Gateway",

        tooltip="LoRa Gateway",

        icon=folium.Icon(

            color="blue",

            icon="wifi",

            prefix="fa"

        )

    ).add_to(fire_map)

    # Illustrative LoRa communication path
    folium.PolyLine(

        locations=[

            [FOREST_LAT, FOREST_LON],

            [latitude, longitude]

        ],

        color="orange",

        weight=3,

        opacity=0.8,

        dash_array="8, 6",

        tooltip=f"Geographical Distance: {distance:.2f} km"

    ).add_to(fire_map)

    # Automatically display both locations
    fire_map.fit_bounds([

        [FOREST_LAT, FOREST_LON],

        [latitude, longitude]

    ])

    return fire_map


# ==========================================
# GPS TRACKING DASHBOARD
# ==========================================

def display_gps_tracking():

    st.header("Forest Fire GPS Tracking")

    st.write(

        "Visualize simulated forest fire locations "
        "and calculate their geographical distance "
        "from the LoRa communication gateway."

    )

    st.info("GPS Simulation Mode")

    # Generate simulated fire location
    if st.button(

        "Generate Simulated Fire Location",

        key="gps_generate_location"

    ):

        latitude, longitude = generate_fire_location()

        st.session_state["fire_latitude"] = latitude

        st.session_state["fire_longitude"] = longitude

    # Display stored GPS coordinates
    if (

        "fire_latitude" in st.session_state

        and "fire_longitude" in st.session_state

    ):

        latitude = st.session_state["fire_latitude"]

        longitude = st.session_state["fire_longitude"]

        distance = calculate_distance(

            FOREST_LAT,

            FOREST_LON,

            latitude,

            longitude

        )

        st.success(

            "Simulated fire incident location generated."

        )

        # GPS information
        st.subheader("Fire Incident Location")

        col1, col2, col3 = st.columns(3)

        col1.metric(

            "Latitude",

            f"{latitude:.6f}°"

        )

        col2.metric(

            "Longitude",

            f"{longitude:.6f}°"

        )

        col3.metric(

            "Distance from Gateway",

            f"{distance:.2f} km"

        )

        # Gateway information
        with st.expander("LoRa Gateway Information"):

            st.write("Monitoring Area: Durg, Chhattisgarh")

            st.write(f"Gateway Latitude: {FOREST_LAT:.6f}°")

            st.write(f"Gateway Longitude: {FOREST_LON:.6f}°")

            st.write(

                f"Geographical Link Distance: "
                f"{distance:.3f} km"

            )

        # Interactive GPS map
        st.subheader("Forest Fire Location & LoRa Gateway")

        fire_map = create_fire_map(

            latitude,

            longitude

        )

        st_folium(

            fire_map,

            width=700,

            height=450,

            key="forest_gps_map",

            returned_objects=[]

        )

        st.caption(

            "The dashed line represents geographical "
            "separation, not verified LoRa connectivity. "
            "Actual communication range depends on "
            "transmission power, antenna gain, spreading "
            "factor, receiver sensitivity and environmental "
            "obstructions."

        )

    else:

        st.info(

            "Click Generate Simulated Fire Location "
            "to start GPS monitoring."

        )