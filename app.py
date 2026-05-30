import streamlit as st
import pandas as pd
import requests
import os
from datetime import datetime
from dotenv import load_dotenv

from database import create_table, add_patient, get_patients, update_patient, delete_patient

# ---------------- LOAD ENV ----------------
load_dotenv()

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
MODEL_NAME = "meta-llama/llama-3-8b-instruct"

# ---------------- INIT DB ----------------
create_table()

st.set_page_config(page_title="Health Prediction App", layout="wide")
st.title("🏥 Health Prediction Application")


# ---------------- AI FUNCTION ----------------
def call_ai_api(glucose, hb, cholesterol):

    prompt = f"""
You are a strict medical classifier.

Return ONLY ONE label:
Healthy
Diabetes Risk
Heart Disease Risk
Anemia Risk

Patient Data:
Glucose: {glucose}
Haemoglobin: {hb}
Cholesterol: {cholesterol}

Answer:
"""

    url = "https://openrouter.ai/api/v1/chat/completions"

    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json"
    }

    data = {
        "model": MODEL_NAME,
        "messages": [
            {"role": "user", "content": prompt}
        ]
    }

    response = requests.post(url, headers=headers, json=data)

    if response.status_code == 200:
        try:
            result = response.json()["choices"][0]["message"]["content"].strip()

            labels = [
                "Healthy",
                "Diabetes Risk",
                "Heart Disease Risk",
                "Anemia Risk"
            ]

            for label in labels:
                if label.lower() in result.lower():
                    return label

            return result

        except Exception:
            return "AI Error"

    else:
        return f"API Error: {response.text}"


# ---------------- VALIDATION ----------------
def validate(name, dob, email, glucose, hb, cholesterol):

    if not name:
        return "Name required"

    if dob > datetime.today().date():
        return "DOB cannot be future date"

    if "@" not in email:
        return "Invalid email"

    if glucose < 0 or hb < 0 or cholesterol < 0:
        return "Values must be positive"

    return "valid"


# ---------------- SIDEBAR MENU ----------------
menu = st.sidebar.selectbox(
    "Menu",
    ["Add Patient", "View Patients", "Update Patient", "Delete Patient"]
)


# ---------------- CREATE ----------------
if menu == "Add Patient":

    st.subheader("➕ Add Patient")

    name = st.text_input("Full Name")

    dob = st.date_input(
        "Date of Birth",
        min_value=datetime(1900, 1, 1),
        max_value=datetime.today()
    )

    email = st.text_input("Email Address")

    glucose = st.number_input("Glucose", min_value=0.0)
    hb = st.number_input("Haemoglobin", min_value=0.0)
    cholesterol = st.number_input("Cholesterol", min_value=0.0)

    if st.button("Save & Predict"):

        check = validate(name, dob, email, glucose, hb, cholesterol)

        if check != "valid":
            st.error(check)
        else:
            remarks = call_ai_api(glucose, hb, cholesterol)

            add_patient((name, str(dob), email, glucose, hb, cholesterol, remarks))

            st.success("Patient Added Successfully!")
            st.info(f"Prediction: {remarks}")


# ---------------- READ ----------------
elif menu == "View Patients":

    st.subheader("📋 Patient Records")

    data = get_patients()

    df = pd.DataFrame(data, columns=[
        "ID", "Full Name", "DOB", "Email",
        "Glucose", "Haemoglobin",
        "Cholesterol", "Remarks"
    ])

    st.dataframe(df, use_container_width=True)


# ---------------- UPDATE ----------------
elif menu == "Update Patient":

    st.subheader("✏️ Update Patient")

    pid = st.number_input("Patient ID", min_value=1)

    name = st.text_input("Full Name")

    dob = st.date_input(
        "Date of Birth",
        min_value=datetime(1900, 1, 1),
        max_value=datetime.today()
    )

    email = st.text_input("Email Address")

    glucose = st.number_input("Glucose", min_value=0.0)
    hb = st.number_input("Haemoglobin", min_value=0.0)
    cholesterol = st.number_input("Cholesterol", min_value=0.0)

    if st.button("Update"):

        remarks = call_ai_api(glucose, hb, cholesterol)

        update_patient(
            pid,
            (name, str(dob), email, glucose, hb, cholesterol, remarks)
        )

        st.success("Patient Updated Successfully!")


# ---------------- DELETE ----------------
elif menu == "Delete Patient":

    st.subheader("🗑️ Delete Patient")

    pid = st.number_input("Patient ID", min_value=1)

    if st.button("Delete"):

        delete_patient(pid)

        st.success("Patient Deleted Successfully!")