import streamlit as st
import pandas as pd
import numpy as np
import random
import plotly.express as px

from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    classification_report,
    confusion_matrix
)


# ==========================================
# MODEL CONFIGURATION
# ==========================================

SMOKE_THRESHOLD = 250

DATASET_SIZE = 1000

RANDOM_STATE = 42

MAX_HISTORY = 100

RISK_LABELS = [
    "LOW",
    "MODERATE",
    "HIGH",
    "CRITICAL"
]

FEATURES = [
    "Temperature",
    "Humidity",
    "Smoke",
    "Leaf_Density"
]


# ==========================================
# RANDOM FOREST MODEL TRAINING
# ==========================================

@st.cache_resource
def train_fire_model():

    rng = np.random.RandomState(RANDOM_STATE)

    # Generate synthetic environmental dataset

    data = pd.DataFrame({

        "Temperature": rng.uniform(
            15, 50, DATASET_SIZE
        ),

        "Humidity": rng.uniform(
            10, 95, DATASET_SIZE
        ),

        "Smoke": rng.uniform(
            0, 500, DATASET_SIZE
        ),

        "Leaf_Density": rng.uniform(
            0, 100, DATASET_SIZE
        )

    })


    # ======================================
    # GENERATE SYNTHETIC RISK LABELS
    # ======================================

    score = (

        data["Temperature"] * 0.35

        + (100 - data["Humidity"]) * 0.25

        + data["Smoke"] * 0.25

        + data["Leaf_Density"] * 0.15

    )

    data["Fire_Risk"] = pd.cut(

        score,

        bins=[
            -np.inf,
            35,
            50,
            65,
            np.inf
        ],

        labels=RISK_LABELS

    )


    # ======================================
    # FEATURE AND TARGET SELECTION
    # ======================================

    X = data[FEATURES]

    y = data["Fire_Risk"]


    # ======================================
    # TRAINING AND TESTING SPLIT
    # ======================================

    X_train, X_test, y_train, y_test = (

        train_test_split(

            X,

            y,

            test_size=0.20,

            random_state=RANDOM_STATE,

            stratify=y

        )

    )


    # ======================================
    # RANDOM FOREST CLASSIFIER
    # ======================================

    model = RandomForestClassifier(

        n_estimators=150,

        max_depth=12,

        random_state=RANDOM_STATE,

        class_weight="balanced"

    )

    model.fit(

        X_train,

        y_train

    )


    # ======================================
    # MODEL TESTING
    # ======================================

    predictions = model.predict(X_test)

    accuracy = accuracy_score(

        y_test,

        predictions

    )

    return (

        model,

        X_test,

        y_test,

        predictions,

        accuracy,

        data

    )


# ==========================================
# MACHINE LEARNING DASHBOARD
# ==========================================

def display_phase26():

    st.header("Machine Learning Evaluation")

    st.caption(

        "Random Forest multiclass risk classification "
        "using synthetic environmental sensor data."

    )


    # ======================================
    # LOAD CACHED TRAINED MODEL
    # ======================================

    (

        model,

        X_test,

        y_test,

        predictions,

        accuracy,

        training_data

    ) = train_fire_model()


    # ======================================
    # PERFORMANCE METRICS
    # ======================================

    precision = precision_score(

        y_test,

        predictions,

        average="weighted",

        zero_division=0

    )

    recall = recall_score(

        y_test,

        predictions,

        average="weighted",

        zero_division=0

    )

    f1 = f1_score(

        y_test,

        predictions,

        average="weighted",

        zero_division=0

    )


    # ======================================
    # DATASET AND MODEL INFORMATION
    # ======================================

    col1, col2, col3 = st.columns(3)

    col1.metric(

        "Dataset Samples",

        len(training_data)

    )

    col2.metric(

        "Training Samples",

        len(training_data) - len(X_test)

    )

    col3.metric(

        "Testing Samples",

        len(X_test)

    )

    st.caption(

        "Random Forest: 150 trees | "
        "Maximum depth: 12 | "
        "Training/testing split: 80:20"

    )


    # ======================================
    # MODEL PERFORMANCE SUMMARY
    # ======================================

    st.subheader("Model Performance")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(

        "Accuracy",

        f"{accuracy * 100:.2f}%"

    )

    col2.metric(

        "Precision",

        f"{precision * 100:.2f}%"

    )

    col3.metric(

        "Recall",

        f"{recall * 100:.2f}%"

    )

    col4.metric(

        "F1 Score",

        f"{f1 * 100:.2f}%"

    )

    st.caption(

        "Precision, recall and F1 score use "
        "support-weighted averaging across risk classes."

    )


    # ======================================
    # COMPACT MODEL EVALUATION TABS
    # ======================================

    tab1, tab2, tab3, tab4 = st.tabs([

        "Confusion Matrix",

        "Classification Report",

        "Feature Importance",

        "Dataset Distribution"

    ])


    # ======================================
    # CONFUSION MATRIX
    # ======================================

    with tab1:

        cm = confusion_matrix(

            y_test,

            predictions,

            labels=RISK_LABELS

        )

        cm_df = pd.DataFrame(

            cm,

            index=RISK_LABELS,

            columns=RISK_LABELS

        )

        fig_cm = px.imshow(

            cm_df,

            text_auto=True,

            color_continuous_scale="Blues",

            title="Random Forest Confusion Matrix",

            labels={

                "x": "Predicted Risk",

                "y": "Actual Risk",

                "color": "Samples"

            }

        )

        fig_cm.update_layout(

            height=400

        )

        st.plotly_chart(

            fig_cm,

            width="stretch",

            key="phase26_confusion_matrix"

        )

        st.caption(

            "Diagonal values represent correctly "
            "classified test samples."

        )


    # ======================================
    # CLASSIFICATION REPORT
    # ======================================

    with tab2:

        report = classification_report(

            y_test,

            predictions,

            labels=RISK_LABELS,

            output_dict=True,

            zero_division=0

        )

        report_df = pd.DataFrame(

            report

        ).transpose()

        report_df = report_df.drop(

            index="accuracy",

            errors="ignore"

        )

        report_df = report_df.rename(

            columns={

                "precision": "Precision",

                "recall": "Recall",

                "f1-score": "F1 Score",

                "support": "Samples"

            }

        )

        st.dataframe(

            report_df.round(3),

            width="stretch"

        )

        st.download_button(

            "Download Classification Report",

            data=report_df.to_csv(),

            file_name="random_forest_classification_report.csv",

            mime="text/csv",

            key="phase26_classification_download"

        )


    # ======================================
    # FEATURE IMPORTANCE
    # ======================================

    with tab3:

        importance_df = pd.DataFrame({

            "Sensor": [

                "Temperature",

                "Humidity",

                "Smoke",

                "Leaf Density"

            ],

            "Importance (%)": (

                model.feature_importances_ * 100

            )

        }).sort_values(

            "Importance (%)",

            ascending=False

        )

        fig_importance = px.bar(

            importance_df,

            x="Sensor",

            y="Importance (%)",

            text_auto=".2f",

            color="Sensor",

            title="Random Forest Feature Importance"

        )

        fig_importance.update_layout(

            height=350,

            showlegend=False

        )

        st.plotly_chart(

            fig_importance,

            width="stretch",

            key="phase26_feature_importance"

        )

        st.caption(

            "Feature importance represents the model's "
            "relative use of each input. It does not "
            "establish real-world causal importance."

        )


    # ======================================
    # DATASET CLASS DISTRIBUTION
    # ======================================

    with tab4:

        distribution = (

            training_data["Fire_Risk"]

            .value_counts()

            .reindex(RISK_LABELS, fill_value=0)

            .reset_index()

        )

        distribution.columns = [

            "Risk Level",

            "Samples"

        ]

        fig_distribution = px.bar(

            distribution,

            x="Risk Level",

            y="Samples",

            color="Risk Level",

            text_auto=True,

            color_discrete_map={

                "LOW": "#2A9D8F",

                "MODERATE": "#E9C46A",

                "HIGH": "#F4A261",

                "CRITICAL": "#E63946"

            },

            title="Synthetic Dataset Class Distribution"

        )

        fig_distribution.update_layout(

            height=350,

            showlegend=False

        )

        st.plotly_chart(

            fig_distribution,

            width="stretch",

            key="phase26_dataset_distribution"

        )

        st.caption(

            "Class distribution helps identify "
            "imbalances in the synthetic dataset."

        )


    # ======================================
    # INTERACTIVE FIRE RISK PREDICTION
    # ======================================

    with st.expander(

        "Interactive Fire Risk Prediction",

        expanded=False

    ):

        st.caption(

            "Adjust environmental parameters to "
            "test the demonstration classifier."

        )


        # ==================================
        # ENVIRONMENTAL INPUTS
        # ==================================

        col1, col2 = st.columns(2)

        with col1:

            temperature = st.slider(

                "Temperature (°C)",

                min_value=15.0,

                max_value=50.0,

                value=35.0,

                key="phase26_temp"

            )

            humidity = st.slider(

                "Humidity (%)",

                min_value=10.0,

                max_value=95.0,

                value=45.0,

                key="phase26_humidity"

            )

        with col2:

            leaf_density = st.slider(

                "Leaf Density (%)",

                min_value=0.0,

                max_value=100.0,

                value=50.0,

                key="phase26_leaf"

            )


        # ==================================
        # INTERNAL SMOKE SIMULATION
        # ==================================

        if "phase26_internal_smoke" not in st.session_state:

            st.session_state.phase26_internal_smoke = (

                random.uniform(0, 500)

            )

        if st.button(

            "Refresh Simulated Smoke Sensor",

            key="phase26_refresh_smoke"

        ):

            st.session_state.phase26_internal_smoke = (

                random.uniform(0, 500)

            )

        smoke = st.session_state.phase26_internal_smoke

        smoke_detected = smoke >= SMOKE_THRESHOLD

        smoke_status = (

            "SMOKE DETECTED"

            if smoke_detected

            else "NO SMOKE"

        )


        # ==================================
        # BINARY SMOKE STATUS
        # ==================================

        if smoke_detected:

            st.error("SMOKE DETECTED")

        else:

            st.success("NO SMOKE")


        # ==================================
        # CREATE MODEL INPUT
        # ==================================

        input_data = pd.DataFrame({

            "Temperature": [temperature],

            "Humidity": [humidity],

            "Smoke": [smoke],

            "Leaf_Density": [leaf_density]

        })


        # ==================================
        # GENERATE MODEL PREDICTION
        # ==================================

        prediction = str(

            model.predict(input_data)[0]

        )

        probabilities = model.predict_proba(

            input_data

        )[0]

        confidence = float(

            np.max(probabilities) * 100

        )


        # ==================================
        # INDEPENDENT SMOKE OVERRIDE
        # ==================================

        final_risk = prediction

        if smoke_detected and prediction in (

            "LOW",

            "MODERATE"

        ):

            final_risk = "HIGH"


        # ==================================
        # DISPLAY PREDICTION RESULTS
        # ==================================

        col1, col2, col3 = st.columns(3)

        col1.metric(

            "Predicted Risk",

            prediction

        )

        col2.metric(

            "Model Confidence",

            f"{confidence:.2f}%"

        )

        col3.metric(

            "Final Alert Level",

            final_risk

        )

        if final_risk == "CRITICAL":

            st.error(

                "CRITICAL RISK — "
                "Immediate field verification required."

            )

        elif final_risk == "HIGH":

            st.error(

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

        if final_risk != prediction:

            st.caption(

                "The final alert level was increased "
                "because smoke was detected independently."

            )


        # ==================================
        # CLASS PROBABILITY DISTRIBUTION
        # ==================================

        probability_df = pd.DataFrame({

            "Risk Level": model.classes_,

            "Class Probability (%)": probabilities * 100

        })

        fig_prob = px.bar(

            probability_df,

            x="Risk Level",

            y="Class Probability (%)",

            color="Risk Level",

            text_auto=".1f",

            range_y=[0, 105],

            category_orders={

                "Risk Level": RISK_LABELS

            },

            color_discrete_map={

                "LOW": "#2A9D8F",

                "MODERATE": "#E9C46A",

                "HIGH": "#F4A261",

                "CRITICAL": "#E63946"

            },

            title="Random Forest Class Probabilities"

        )

        fig_prob.update_layout(

            height=300,

            showlegend=False

        )

        st.plotly_chart(

            fig_prob,

            width="stretch",

            key="phase26_probability_chart"

        )


        # ==================================
        # SAVE PREDICTION HISTORY
        # ==================================

        if "phase26_history" not in st.session_state:

            st.session_state.phase26_history = []

        if st.button(

            "Save Prediction",

            key="phase26_save"

        ):

            record = {

                "Timestamp": pd.Timestamp.now(),

                "Temperature": temperature,

                "Humidity": humidity,

                "Smoke Detection": smoke_status,

                "Leaf Density": leaf_density,

                "Predicted Risk": prediction,

                "Model Confidence (%)": round(

                    confidence,

                    2

                ),

                "Final Alert Level": final_risk

            }

            st.session_state.phase26_history.append(

                record

            )

            st.session_state.phase26_history = (

                st.session_state.phase26_history[-MAX_HISTORY:]

            )

            st.success("Prediction saved.")


    # ======================================
    # HIDE EMPTY PREDICTION HISTORY
    # ======================================

    history_records = st.session_state.get(

        "phase26_history",

        []

    )

    if history_records:

        history_df = pd.DataFrame(

            history_records

        )


        # Convert any older numerical smoke records

        if "Smoke" in history_df.columns:

            legacy_smoke = pd.to_numeric(

                history_df["Smoke"],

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

            if "Smoke Detection" not in history_df.columns:

                history_df["Smoke Detection"] = legacy_status

            else:

                history_df["Smoke Detection"] = (

                    history_df["Smoke Detection"]

                    .fillna(legacy_status)

                )

            history_df = history_df.drop(

                columns=["Smoke"]

            )


        # ==================================
        # COMPACT PREDICTION HISTORY
        # ==================================

        with st.expander(

            f"Saved Predictions ({len(history_df)})"

        ):

            st.dataframe(

                history_df,

                width="stretch",

                hide_index=True

            )

            col1, col2 = st.columns(2)

            with col1:

                st.download_button(

                    "Download Prediction History",

                    data=history_df.to_csv(index=False),

                    file_name="fire_risk_prediction_history.csv",

                    mime="text/csv",

                    key="phase26_download"

                )

            with col2:

                if st.button(

                    "Clear Prediction History",

                    key="phase26_clear_history"

                ):

                    st.session_state.phase26_history = []

                    st.rerun()


    # ======================================
    # MODEL LIMITATIONS
    # ======================================

    st.caption(

        "Evaluation uses synthetic, rule-generated labels. "
        "These results do not establish real-world forest "
        "fire detection accuracy. This multiclass model "
        "is separate from the saved live MQTT prediction model."

    )