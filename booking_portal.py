
import os
import re
from datetime import date
from pathlib import Path

import requests
import streamlit as st
from dotenv import load_dotenv


# Load Supabase settings from the project's .env file
HERE = Path(__file__).resolve().parent
load_dotenv(HERE / ".env")

st.set_page_config(
    page_title="Request an Appointment | Professional Dryer Duct Cleaning",
    page_icon="🌀",
    layout="centered",
    initial_sidebar_state="collapsed",
)

st.markdown("""
<style>
  .stApp { background: #f4f7fb; }
  .block-container {
      max-width: 760px;
      padding-top: 2rem;
      padding-bottom: 3rem;
  }
  .brand {
      background: linear-gradient(120deg,#102b49,#24577e);
      color: white;
      padding: 1.5rem 1.6rem;
      border-radius: 16px;
      margin-bottom: 1.2rem;
  }
  .brand h1 {
      color: white;
      font-size: 1.75rem;
      margin: 0 0 .35rem 0;
  }
  .brand p { color: #e7eef5; margin: 0; }
  .gold { color: #e7b94f; font-weight: 700; }
  div.stButton > button[kind="primary"],
  div.stFormSubmitButton > button[kind="primary"] {
      background: #173d61;
      border-color: #173d61;
  }
  .foot {
      text-align: center;
      color: #526273;
      font-size: .9rem;
      padding-top: 1rem;
  }
</style>
<div class="brand">
  <h1>Professional Dryer Duct Cleaning, LLC</h1>
  <p><span class="gold">Fire Prevention</span> ·
     <span class="gold">Energy Efficiency</span> · Peace of Mind</p>
  <p style="margin-top:.65rem">
     Residential &amp; commercial dryer vent cleaning
  </p>
</div>
""", unsafe_allow_html=True)


st.title("Request an Appointment")

st.write(
    "Tell us a little about your dryer vent cleaning needs. "
    "We'll review your preferred date and contact you to confirm availability."
)

st.info(
    "Submitting this form is a request only. Your appointment is "
    "**not confirmed** until we review it and contact you."
)


# Supabase public credentials
supabase_url = os.environ.get("SUPABASE_URL", "").rstrip("/")
anon_key = os.environ.get("SUPABASE_ANON_KEY", "")

try:
    supabase_url = str(
        st.secrets.get("SUPABASE_URL", supabase_url)
    ).rstrip("/")
    anon_key = str(
        st.secrets.get("SUPABASE_ANON_KEY", anon_key)
    )
except Exception:
    pass

if not supabase_url or not anon_key:
    st.error(
        "Online booking setup is incomplete. "
        "Please call 405-850-5952."
    )
    st.stop()

with st.form("public_booking_request"):

    st.subheader("Your contact information")

    name = st.text_input("Full name *", max_chars=120)

    c1, c2 = st.columns(2)

    phone = c1.text_input(
        "Phone number *",
        max_chars=30,
        placeholder="405-555-0123",
    )

    email = c2.text_input(
        "Email address",
        max_chars=254,
        placeholder="you@example.com",
    )

    address = st.text_input(
        "Service address *",
        max_chars=250,
        placeholder="Street, city, ZIP",
    )

    st.subheader("Preferred appointment")

    territory = st.selectbox(
        "Service area *",
        ["Central", "Southwest"],
        help=(
            "Central: Edmond, OKC, Piedmont, Yukon, Warr Acres "
            "and Arcadia. Southwest: Rush Springs, Marlow, Duncan, "
            "Chickasha, Ninnekah, Alex, Central High and Agawam."
        ),
    )

    requested_date = st.date_input(
        "Preferred date *",
        min_value=date.today(),
    )

    if territory == "Central":
        time_options = [
            f"{h:02d}:{m:02d}"
            for h in range(14, 21)
            for m in (0, 30)
        ]
    else:
        time_options = [
            f"{h:02d}:00"
            for h in range(9, 16)
        ]

    requested_start = st.selectbox(
        "Preferred start time *",
        time_options,
    )

    st.subheader("Service details")

    service = st.selectbox(
        "What service do you need?",
        [
            "Standard Cleaning",
            "Deep Clean",
            "Commercial service",
            "Not sure — please advise",
        ],
    )

    notes = st.text_area(
        "Additional details (optional)",
        max_chars=1500,
        placeholder=(
            "Number of dryers, access instructions, "
            "or anything else we should know."
        ),
    )

    st.caption(
        "Online requests are currently for Monday–Thursday. "
        "If you need a different day, call 405-850-5952."
    )

    submitted = st.form_submit_button(
        "Send Appointment Request",
        type="primary",
        use_container_width=True,
    )


if submitted:

    clean_phone = "".join(
        ch for ch in phone if ch.isdigit()
    )

    if not name.strip() or not phone.strip() or not address.strip():

        st.error(
            "Please complete your name, phone number, "
            "and service address."
        )

    elif len(clean_phone) < 7:

        st.error("Please enter a valid phone number.")

    elif email.strip() and not re.match(
        r"^[^\s@]+@[^\s@]+\.[^\s@]+$",
        email.strip(),
    ):

        st.error(
            "Please enter a valid email address "
            "or leave the email field blank."
        )

    elif requested_date < date.today():

        st.error("Please choose today or a future date.")

    elif requested_date.weekday() > 3:

        st.error(
            "Please choose Monday through Thursday, "
            "or call 405-850-5952 for help."
        )

    else:

        payload = {
            "customer_name": name.strip(),
            "phone": phone.strip(),
            "email": email.strip() or None,
            "service_address": address.strip(),
            "territory": territory,
            "requested_date": requested_date.isoformat(),
            "requested_start": requested_start,
            "duration_minutes": 60,
            "service_type": service,
            "customer_notes": notes.strip() or None,
            "status": "Pending",
            "quoted_amount": 0,
        }

        try:

            response = requests.post(
                supabase_url + "/rest/v1/booking_requests",
                headers={
                    "apikey": anon_key,
                    "Authorization": f"Bearer {anon_key}",
                    "Content-Type": "application/json",
                    "Prefer": "return=minimal",
                },
                json=payload,
                timeout=20,
            )

            response.raise_for_status()

            st.success(
                "Your appointment request was received! "
                "We'll review your preferred date and contact you. "
                "This is not yet a confirmed appointment."
            )

            st.balloons()

        except requests.RequestException as exc:

            if exc.response is not None:

                st.error(
                    f"Supabase error: HTTP {exc.response.status_code}"
                )

                st.code(exc.response.text[:1000])

            else:

                st.error(f"Connection error: {exc}")

st.markdown(
    '<div class="foot">Professional Dryer Duct Cleaning, LLC'
    ' · 405-850-5952</div>',
    unsafe_allow_html=True,
)
