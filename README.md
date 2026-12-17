# An IoT-Based Forest Fire Detection System Using Multi-Sensor Fusion, LoRa Communication, and Machine Learning

## Project Overview

This project presents an IoT-based early forest fire detection and monitoring system integrating environmental sensor fusion, LoRa communication range optimization, MQTT communication, machine learning and geospatial visualization.

The system provides an interactive dashboard developed using Streamlit.

## Objectives

- Early detection of potential forest fires.
- Improvement of modeled LoRa communication range.
- Environmental monitoring using multiple sensors.
- Machine learning-based fire risk classification.
- Location-based fire risk monitoring.
- Automated alert generation.

## Key Features

- Multi-sensor fire risk assessment.
- Temperature, humidity, smoke, flame and leaf density monitoring.
- LoRa spreading factor optimization.
- Baseline SF7 and optimized SF12 comparison.
- RSSI, link margin, packet delivery and airtime analysis.
- Interactive 3D forest network visualization.
- MQTT-based sensor communication.
- Geospatial fire risk heatmap.
- Random Forest machine learning classification.
- Historical data analytics.
- Downloadable performance reports.
- System integration and health monitoring.

## System Architecture

Sensor Nodes → LoRa Communication → Gateway → MQTT Broker → Streamlit Dashboard → Fire Risk Analysis and Alerts

## Technologies Used

- Python
- Streamlit
- LoRa
- MQTT
- Random Forest
- Scikit-learn
- Plotly
- Folium
- Pandas
- NumPy

## Installation and Execution

Install the required dependencies:

```bash
pip install -r requirements.txt
```

Run the application:

```bash
python -m streamlit run main.py
```

## LoRa Range Optimization

The system compares baseline SF7 and optimized SF12 configurations under identical environmental and radio conditions.

Higher spreading factors improve receiver sensitivity and link margin, resulting in an increased analytical communication range, with the trade-off of increased packet airtime.

## Project Team

- Soumya Mehta
- Tanishq Awasthi
- Yuvraj Singh

## Project Guide

Prof. Nitesh Soni

Department of Electronics and Communication Engineering

Medi-Caps University

## Limitations

This project is an academic prototype. Virtual sensor readings, analytical LoRa performance estimates and synthetic machine learning evaluation results require physical field validation before real-world deployment.

## Application Status

Academic Final-Year Engineering Project.

## Live Application

[Launch Forest Fire Detection System](https://forestfirelora-rwnkalrgkt9djv5anbh6xz.streamlit.app)

The application is deployed on Streamlit Community Cloud.
No local installation is required to access the online dashboard.
