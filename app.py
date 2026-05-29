import streamlit as st
import pandas as pd
import os
from datetime import datetime
from dotenv import load_dotenv

from database import create_table, add_patient, get_patients, update_patient, delete_patient

load_dotenv()

create_table()

st.set_page_config(page_title="Health Prediction App", layout="wide")

st.title("🏥 Health Prediction Application")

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


# ---------------- HYBRID PREDICTION (FIXED LOGIC) ----------------
def call_ai_api(glucose, hb, cholesterol):

    # ✅ RULE BASED (ACCURATE + STABLE)

    if glucose < 110 and hb >= 13 and cholesterol < 200:
        return "Healthy"

    if glucose >= 140:
        return "Diabetes Risk"

    if cholesterol >= 240:
        return "Heart Disease Risk"

    if hb < 12:
        return "Anemia Risk"

    # fallback
    return "Healthy"


# ---------------- MENU ----------------
menu = st.sidebar.selectbox(
    "Menu",
    ["Add Patient", "View Patients", "Update Patient", "Delete Patient"]
)


# ---------------- ADD PATIENT ----------------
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
            st.info(remarks)


# ---------------- VIEW ----------------
elif menu == "View Patients":

    st.subheader("📋 Patient Records")

    data = get_patients()

    df = pd.DataFrame(data, columns=[
        "ID", "Full Name", "DOB", "Email", "Glucose", "Haemoglobin", "Cholesterol", "Remarks"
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

        update_patient(pid, (name, str(dob), email, glucose, hb, cholesterol, remarks))

        st.success("Patient Updated Successfully!")


# ---------------- DELETE ----------------
elif menu == "Delete Patient":

    st.subheader("🗑️ Delete Patient")

    pid = st.number_input("Patient ID", min_value=1)

    if st.button("Delete"):

        delete_patient(pid)
        st.success("Patient Deleted Successfully!")