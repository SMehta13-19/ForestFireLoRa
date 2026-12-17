import numpy as np
import plotly.graph_objects as go


def create_forest():

    fig = go.Figure()

    # ==========================================
    # FOREST GROUND
    # ==========================================

    fig.add_trace(go.Mesh3d(

        x=[0, 50, 50, 0],

        y=[0, 0, 50, 50],

        z=[0, 0, 0, 0],

        color="forestgreen",

        opacity=0.7,

        name="Forest Ground"

    ))

    # ==========================================
    # FOREST VEGETATION
    # ==========================================

    np.random.seed(42)

    for i in range(60):

        x = np.random.uniform(2, 48)

        y = np.random.uniform(2, 48)

        height = np.random.uniform(3, 7)

        # Tree trunk
        fig.add_trace(go.Scatter3d(

            x=[x, x],

            y=[y, y],

            z=[0, height * 0.5],

            mode="lines",

            line=dict(
                color="saddlebrown",
                width=5
            ),

            showlegend=False,

            hoverinfo="skip"

        ))

        # Tree canopy
        fig.add_trace(go.Scatter3d(

            x=[x],

            y=[y],

            z=[height],

            mode="markers",

            marker=dict(

                size=9,

                color="green",

                symbol="diamond"

            ),

            name="Forest Vegetation" if i == 0 else None,

            showlegend=(i == 0)

        ))

    # ==========================================
    # LoRa COMMUNICATION GATEWAY
    # ==========================================

    fig.add_trace(go.Scatter3d(

        x=[25],

        y=[25],

        z=[8],

        mode="markers+text",

        marker=dict(

            size=12,

            color="blue"

        ),

        text=["LoRa Gateway"],

        textposition="top center",

        name="LoRa Gateway"

    ))

    # ==========================================
    # IoT SENSOR NODES
    # ==========================================

    sensor_x = [10, 15, 35, 40, 20, 30]

    sensor_y = [10, 35, 15, 40, 25, 30]

    sensor_z = [2] * len(sensor_x)

    fig.add_trace(go.Scatter3d(

        x=sensor_x,

        y=sensor_y,

        z=sensor_z,

        mode="markers+text",

        marker=dict(

            size=7,

            color="cyan"

        ),

        text=[
            f"S{i + 1}"
            for i in range(len(sensor_x))
        ],

        textposition="top center",

        name="IoT Sensor Nodes"

    ))

    # ==========================================
    # LoRa NETWORK VISUALIZATION
    # ==========================================

    for i in range(len(sensor_x)):

        fig.add_trace(go.Scatter3d(

            x=[sensor_x[i], 25],

            y=[sensor_y[i], 25],

            z=[sensor_z[i], 8],

            mode="lines",

            line=dict(

                color="orange",

                width=3,

                dash="dash"

            ),

            opacity=0.7,

            name="Illustrative LoRa Link",

            showlegend=(i == 0),

            hoverinfo="skip"

        ))

    # ==========================================
    # VISUALIZATION LAYOUT
    # ==========================================

    fig.update_layout(

        title="3D Forest & LoRa Network Visualization",

        scene=dict(

            xaxis_title="X (meters)",

            yaxis_title="Y (meters)",

            zaxis_title="Height (meters)",

            aspectmode="manual",

            aspectratio=dict(

                x=1,

                y=1,

                z=0.5

            )

        ),

        legend=dict(

            orientation="h",

            y=-0.1

        ),

        height=650

    )

    return fig