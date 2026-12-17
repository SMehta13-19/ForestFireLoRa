import streamlit as st
from streamlit_autorefresh import st_autorefresh


# ==========================================
# AUTOMATIC DASHBOARD REFRESH
# ==========================================

def display_phase30():

    # ======================================
    # CHECK MQTT ACTIVITY
    # ======================================

    receiver = st.session_state.get(
        "phase28_receiver"
    )

    publisher = st.session_state.get(
        "phase29_publisher"
    )

    receiver_active = (

        receiver is not None

        and (

            receiver.connected

            or receiver.status == "Connecting..."

        )

    )

    publisher_active = (

        publisher is not None

        and publisher.running

    )

    mqtt_active = (

        receiver_active or publisher_active

    )


    # ======================================
    # REFRESH CONFIGURATION
    # ======================================

    enable_refresh = st.toggle(

        "Enable Automatic Refresh",

        value=True,

        key="phase30_enable_refresh"

    )

    col1, col2 = st.columns([2, 1])

    with col1:

        refresh_interval = st.selectbox(

            "Refresh Interval",

            [1, 3, 5, 10],

            index=1,

            format_func=lambda value: (
                f"{value} seconds"
            ),

            key="phase30_refresh_interval",

            disabled=not enable_refresh

        )

    with col2:

        st.write("")

        st.write("")

        if st.button(

            "Refresh Now",

            key="phase30_manual_refresh",

            width="stretch"

        ):

            st.rerun()


    # ======================================
    # AUTOMATIC REFRESH CONTROL
    # ======================================

    if enable_refresh and mqtt_active:

        st_autorefresh(

            interval=refresh_interval * 1000,

            key="phase30_autorefresh"

        )

        st.caption(

            f"Automatic refresh active every "
            f"{refresh_interval} seconds."

        )

    elif enable_refresh:

        st.caption(

            "Automatic refresh will activate "
            "when MQTT communication starts."

        )

    else:

        st.caption(

            "Automatic refresh disabled."

        )