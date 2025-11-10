import streamlit as st
import smtplib
from email.mime.text import MIMEText

# -------- Email Sending Function ----------
def send_email(result_text, receiver_email):
    sender_email = "your_email@gmail.com"
    sender_password = "your_app_password"  # Gmail App Password

    msg = MIMEText(result_text)
    msg['Subject'] = "Generation Loss Calculation Result"
    msg['From'] = sender_email
    msg['To'] = receiver_email

    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(sender_email, sender_password)
            server.send_message(msg)
        return "✅ Email sent successfully!"
    except Exception as e:
        return f"❌ Email sending failed: {e}"


# -------- Streamlit Page Setup ----------
st.set_page_config(page_title="Generation Loss Calculator", layout="centered")
st.title("⚡ Generation Loss Calculator (Web App)")

st.write("Simple web tool for calculating generation loss with frequency dead-band logic.")


# ---------------- RESET BUTTON LOGIC ----------------
if "reset" not in st.session_state:
    st.session_state.reset = False

def reset_inputs():
    st.session_state.reset = True


# ---------------- INPUT FIELDS ----------------
assets = {
    "CEP (10%)": 0.10,
    "BFP (50%)": 0.50,
    "FD FAN (50%)": 0.50
}

if st.session_state.reset:
    asset_name = st.selectbox("Select Tripped Asset", list(assets.keys()), index=0)
    selling_price = st.number_input("Selling Price (₹/unit)", min_value=0.0, max_value=10.0, value=0.0)
    fuel_price = st.number_input("Fuel Price (₹/unit)", min_value=0.5, max_value=3.0, value=0.5)
    frequency = st.number_input("Grid Frequency (Hz)", min_value=48.5, max_value=51.0, value=49.50)
    hours = st.number_input("Trip Duration (Hours)", min_value=0.0, value=0.0)
    st.session_state.reset = False
else:
    asset_name = st.selectbox("Select Tripped Asset", list(assets.keys()))
    selling_price = st.number_input("Selling Price (₹/unit)", min_value=0.0, max_value=10.0, value=0.0)
    fuel_price = st.number_input("Fuel Price (₹/unit)", min_value=0.5, max_value=3.0, value=0.5)
    frequency = st.number_input("Grid Frequency (Hz)", min_value=48.5, max_value=51.0, value=49.50)
    hours = st.number_input("Trip Duration (Hours)", min_value=0.0)


calculate = st.button("🔍 Calculate Generation Loss")
reset_button = st.button("🔄 Reset Inputs", on_click=reset_inputs)


# ---------------- CALCULATION ----------------
rated_capacity_mwh = 600
rated_capacity_units = rated_capacity_mwh * 1000
loss_percentage = assets[asset_name]

if calculate:
    if 49.97 <= frequency <= 50.03:
        result_text = "✅ Frequency is in Dead Band (49.97 – 50.03 Hz). No Generation Loss."
        st.info(result_text)

    else:
        units_lost = round(rated_capacity_units * loss_percentage * hours, 2)
        margin = selling_price - fuel_price
        loss_per_unit = round(1.2 * margin, 2)
        total_loss = round(units_lost * loss_per_unit, 2)

        result_text = (
            f"Asset: {asset_name}\n"
            f"Frequency: {frequency:.2f} Hz\n"
            f"Units Lost: {units_lost:.2f}\n"
            f"Loss per Unit: ₹{loss_per_unit:.2f}\n"
            f"Total Loss: ₹{total_loss:.2f} INR"
        )

        st.success("✅ Calculation Completed!")
        st.write("### 📊 Generation Loss Report")
        st.code(result_text)

    st.write("### 📧 Email the Result")
    email_id = st.text_input("Enter recipient email")
    if st.button("Send Email"):
        if email_id.strip() == "":
            st.error("❌ Please enter a valid email.")
        else:
            msg = send_email(result_text, email_id)
            st.write(msg)
