import folium
import streamlit as st
import pandas as pd

from geopy.distance import geodesic
from streamlit_folium import st_folium


# ==========================================
# SIMULATED FIREFIGHTING STATIONS
# ==========================================

FIRE_STATIONS = {

    "Station 1 - Durg": (21.1900, 81.2840),

    "Station 2 - Bhilai": (21.2140, 81.3500),

    "Station 3 - Supela": (21.2050, 81.3100),

    "Station 4 - Risali": (21.2300, 81.3200)

}


# ==========================================
# NEAREST FIREFIGHTING STATION
# ==========================================

def find_nearest_station(fire_location):

    distances = {}

    for station, coordinates in FIRE_STATIONS.items():

        distance = geodesic(

            fire_location,

            coordinates

        ).kilometers

        distances[station] = distance

    nearest_station = min(

        distances,

        key=distances.get

    )

    return nearest_station, distances


# ==========================================
# EMERGENCY RESOURCE ALLOCATION
# ==========================================

def display_resource_allocation():

    st.divider()

    st.header("Emergency Resource Allocation")

    st.write(

        "Identify the nearest simulated firefighting "
        "station using GPS coordinates and geodesic "
        "distance calculations."

    )

    st.info("Emergency Response Planning Simulation")

    # ==========================================
    # FIRE INCIDENT GPS LOCATION
    # ==========================================

    if (

        "fire_latitude" in st.session_state

        and "fire_longitude" in st.session_state

    ):

        fire_lat = st.session_state["fire_latitude"]

        fire_lon = st.session_state["fire_longitude"]

    else:

        fire_lat = 21.1900

        fire_lon = 81.2840

        st.warning(

            "No fire incident coordinates available. "
            "Using the default demonstration location."

        )

    try:

        fire_lat = float(fire_lat)

        fire_lon = float(fire_lon)

        if not (

            -90 <= fire_lat <= 90

            and -180 <= fire_lon <= 180

        ):

            raise ValueError("Invalid GPS coordinates")

    except (TypeError, ValueError):

        st.error("Invalid fire incident location.")

        return

    fire_location = (fire_lat, fire_lon)

    # ==========================================
    # DISPLAY FIRE INCIDENT COORDINATES
    # ==========================================

    st.subheader("Fire Incident Location")

    col1, col2 = st.columns(2)

    col1.metric(

        "Latitude",

        f"{fire_lat:.6f}"

    )

    col2.metric(

        "Longitude",

        f"{fire_lon:.6f}"

    )

    # ==========================================
    # CALCULATE STATION DISTANCES
    # ==========================================

    nearest_station, distances = find_nearest_station(

        fire_location

    )

    ranked_stations = sorted(

        distances.items(),

        key=lambda item: item[1]

    )

    # ==========================================
    # FIREFIGHTING STATION DISTANCE ANALYSIS
    # ==========================================

    st.subheader("Fire Station Distance Analysis")

    station_records = []

    for rank, (station, distance) in enumerate(

        ranked_stations,

        start=1

    ):

        station_records.append({

            "Rank": rank,

            "Fire Station": station,

            "Distance (km)": round(distance, 2),

            "Recommendation": (

                "NEAREST STATION"

                if station == nearest_station

                else "ALTERNATIVE STATION"

            )

        })

    station_df = pd.DataFrame(station_records)

    st.dataframe(

        station_df,

        width="stretch",

        hide_index=True

    )

    # ==========================================
    # RECOMMENDED RESPONSE STATION
    # ==========================================

    st.subheader("Recommended Response Station")

    st.success(

        f"Nearest Firefighting Station: {nearest_station}"

    )

    col1, col2 = st.columns(2)

    col1.metric(

        "Estimated Distance",

        f"{distances[nearest_station]:.2f} km"

    )

    col2.metric(

        "Simulated Stations Evaluated",

        len(FIRE_STATIONS)

    )

    st.caption(

        "Station selection is based on geographical "
        "distance only, not actual resource availability."

    )

    # ==========================================
    # EMERGENCY RESPONSE MAP
    # ==========================================

    response_map = folium.Map(

        location=fire_location,

        zoom_start=13,

        control_scale=True

    )

    # Fire incident marker
    folium.Marker(

        location=fire_location,

        popup="Simulated Fire Incident",

        tooltip="Fire Incident Location",

        icon=folium.Icon(

            color="red",

            icon="fire",

            prefix="fa"

        )

    ).add_to(response_map)

    # ==========================================
    # FIREFIGHTING STATION MARKERS
    # ==========================================

    for station, coordinates in FIRE_STATIONS.items():

        is_nearest = station == nearest_station

        marker_color = (

            "green"

            if is_nearest

            else "blue"

        )

        popup_text = (

            f"<b>{station}</b><br>"

            f"Distance: {distances[station]:.2f} km<br>"

            f"Status: "

            f"{'Nearest Station' if is_nearest else 'Alternative Station'}"

        )

        folium.Marker(

            location=coordinates,

            popup=folium.Popup(

                popup_text,

                max_width=250

            ),

            tooltip=station,

            icon=folium.Icon(

                color=marker_color,

                icon="home",

                prefix="fa"

            )

        ).add_to(response_map)

    # ==========================================
    # NEAREST STATION CONNECTION
    # ==========================================

    station_coordinates = FIRE_STATIONS[

        nearest_station

    ]

    folium.PolyLine(

        locations=[

            station_coordinates,

            fire_location

        ],

        color="green",

        weight=4,

        opacity=0.8,

        dash_array="8, 8",

        tooltip=(

            f"Direct Distance: "

            f"{distances[nearest_station]:.2f} km"

        )

    ).add_to(response_map)

    # Fit all locations within the map
    map_locations = [

        fire_location,

        *FIRE_STATIONS.values()

    ]

    response_map.fit_bounds(map_locations)

    # ==========================================
    # DISPLAY RESPONSE MAP
    # ==========================================

    st.subheader("Emergency Response Planning Map")

    st_folium(

        response_map,

        width=700,

        height=450,

        key="resource_allocation_map",

        returned_objects=[]

    )

    st.markdown(

        """
        **Map Legend**

        - 🔴 Simulated fire incident
        - 🟢 Nearest firefighting station
        - 🔵 Alternative firefighting stations
        - Green dashed line: Direct geographical distance
        """

    )

    # ==========================================
    # EMERGENCY RESPONSE RECOMMENDATIONS
    # ==========================================

    st.subheader("Emergency Response Recommendations")

    st.markdown(

        """
        1. Verify the detected fire incident location.
        2. Identify the nearest firefighting station.
        3. Confirm personnel and equipment availability.
        4. Evaluate actual road accessibility.
        5. Notify authorized forest monitoring personnel.
        6. Continue monitoring environmental sensor readings.
        """

    )

    # ==========================================
    # DOWNLOAD RESOURCE ALLOCATION REPORT
    # ==========================================

    st.download_button(

        label="Download Resource Allocation Report",

        data=station_df.to_csv(index=False),

        file_name="fire_resource_allocation_report.csv",

        mime="text/csv",

        key="resource_allocation_download"

    )

    # ==========================================
    # SYSTEM LIMITATIONS
    # ==========================================

    st.info(

        "Firefighting station locations are simulated. "
        "Distances are calculated using the geodesic "
        "distance method. The displayed connection is "
        "not an actual road navigation route. "
        "No emergency personnel are automatically dispatched."

    )