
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
  .stApp {
      background: #f4f7fb;
      color: #172536;
      color-scheme: light;
  }
  .block-container {
      max-width: 760px;
      padding-top: 1.25rem;
      padding-bottom: 3rem;
      padding-left: 1rem;
      padding-right: 1rem;
  }
  .brand {
      background: linear-gradient(120deg,#102b49,#24577e);
      color: white;
      padding: 1.35rem 1.25rem;
      border-radius: 16px;
      margin-bottom: 1.2rem;
  }
  .brand h1 {
      color: white !important;
      font-size: 1.65rem;
      margin: 0 0 .35rem 0;
  }
  .brand p { color: #e7eef5 !important; margin: 0; }
  .gold { color: #e7b94f; font-weight: 700; }
  /* High-contrast fields for phones and desktop */
  div[data-baseweb="input"] input,
  div[data-baseweb="textarea"] textarea,
  div[data-baseweb="select"] > div,
  div[data-baseweb="datepicker"] input,
  .stDateInput input,
  .stTextInput input,
  .stTextArea textarea {
      background-color: #ffffff !important;
      color: #172536 !important;
      -webkit-text-fill-color: #172536 !important;
      border-color: #9aaabd !important;
      opacity: 1 !important;
  }
  div[data-baseweb="select"] span,
  div[data-baseweb="select"] input {
      color: #172536 !important;
      -webkit-text-fill-color: #172536 !important;
  }
  input::placeholder, textarea::placeholder {
      color: #64748b !important;
      -webkit-text-fill-color: #64748b !important;
      opacity: 1 !important;
  }
  label, .stMarkdown, .stCaption {
      color: #172536 !important;
  }
  [data-testid="stWidgetLabel"] p,
  [data-testid="stWidgetLabel"] label,
  .stTextInput label,
  .stDateInput label,
  .stSelectbox label,
  .stTextArea label,
  .stCheckbox label {
      color: #102b49 !important;
      font-size: 1rem !important;
      font-weight: 750 !important;
      opacity: 1 !important;
  }
  [data-testid="stWidgetLabel"] {
      opacity: 1 !important;
  }
  div.stButton > button[kind="primary"],
  div.stFormSubmitButton > button[kind="primary"] {
      background: #173d61;
      border-color: #173d61;
      color: #ffffff !important;
      min-height: 3rem;
      font-weight: 700;
  }
  .foot {
      text-align: center;
      color: #526273;
      font-size: .9rem;
      padding-top: 1rem;
  }
  @media (max-width: 640px) {
      .block-container {
          padding-top: .75rem;
          padding-left: .8rem;
          padding-right: .8rem;
      }
      .brand { padding: 1.1rem 1rem; }
      .brand h1 { font-size: 1.35rem; }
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

# Streamlit Community Cloud credentials are supplied through App Secrets.
try:
    supabase_url = str(
        st.secrets.get("SUPABASE_URL", supabase_url)
    ).rstrip("/")
    anon_key = str(
        st.secrets.get("SUPABASE_ANON_KEY", anon_key)
    )
except Exception:
    # Local .env credentials continue to work when cloud secrets are absent.
    pass

@st.cache_data(ttl=86400, show_spinner=False)
def lookup_neighborhood(service_address: str) -> str:
    """Look up a named neighborhood/suburb; return a safe fallback if absent."""
    try:
        result = requests.get(
            "https://nominatim.openstreetmap.org/search",
            params={
                "q": service_address,
                "format": "jsonv2",
                "addressdetails": 1,
                "limit": 1,
                "countrycodes": "us",
            },
            headers={
                "User-Agent": "ProfessionalDryerDuctCleaningBooking/1.0 (prodryerductcleaning@yahoo.com)"
            },
            timeout=8,
        )
        result.raise_for_status()
        matches = result.json()
        if not matches:
            return "Not found"
        parts = matches[0].get("address", {})
        for key in ("neighbourhood", "suburb", "quarter", "city_district", "borough"):
            value = parts.get(key)
            if value:
                return str(value).strip()
        return "Not found"
    except Exception:
        return "Not found"


if not supabase_url or not anon_key:
    st.error(
        "Online booking setup is incomplete. "
        "Please call 405-850-5952."
    )
    st.stop()


with st.form("public_booking_request"):

    st.subheader("Your contact information")

    name = st.text_input("Full name *", max_chars=120)

    phone = st.text_input(
        "Phone number *",
        max_chars=30,
        placeholder="405-555-0123",
    )

    email = st.text_input(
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

    time_labels = [
        f"{(int(t[:2]) % 12) or 12}:{t[3:]} {'AM' if int(t[:2]) < 12 else 'PM'}"
        for t in time_options
    ]
    selected_time_label = st.selectbox(
        "Preferred start time *",
        time_labels,
    )
    # Keep the database/scheduling value in 24-hour HH:MM format.
    requested_start = time_options[time_labels.index(selected_time_label)]

    st.subheader("Home details")

    stories = st.selectbox(
        "How many stories is your house?",
        ["1", "2"],
    )

    vent_exit = st.selectbox(
        "Does your dryer vent exit through the wall or roof?",
        ["Wall", "Roof"],
    )

    st.subheader("Service")

    st.markdown("**Complete Duct Cleaning**")
    st.markdown(
        "- Full-Line Rotary Brush & Vacuum\n"
        "- Before and after air flow measurement\n"
        "- Video inspection, if needed*"
    )
    service = "Complete Duct Cleaning"

    st.subheader("Appointment type")

    single_residence = st.checkbox("Single residence")

    pm_col, pm_name_col = st.columns([1, 2])
    with pm_col:
        property_management = st.checkbox("Property Management")
    with pm_name_col:
        property_name = st.text_input(
            "Property/Company Name",
            max_chars=150,
            placeholder="Enter property or company name",
        )

    hoa_col, hoa_name_col = st.columns([1, 2])
    with hoa_col:
        hoa_service_plan = st.checkbox("HOA Service Plan")
    with hoa_name_col:
        hoa_name = st.text_input(
            "HOA Name",
            max_chars=150,
            placeholder="Enter HOA name",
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
        "We use the service address to look for a neighborhood name through OpenStreetMap. "
        "If the map data does not identify one, it will show as Not found. "
        "*Video inspection performed when needed. "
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

    elif property_management and not property_name.strip():

        st.error("Please enter the Property/Company Name.")

    elif hoa_service_plan and not hoa_name.strip():

        st.error("Please enter the HOA Name.")

    elif requested_date < date.today():

        st.error("Please choose today or a future date.")

    elif requested_date.weekday() > 3:

        st.error(
            "Please choose Monday through Thursday, "
            "or call 405-850-5952 for help."
        )

    else:

        detail_lines = [
            f"Appointment type - Single residence: {'Yes' if single_residence else 'No'}",
            f"Number of stories: {stories}",
            f"Dryer vent exits through: {vent_exit}",
            f"Appointment type - Property Management: {'Yes' if property_management else 'No'}",
            f"Property/Company Name: {property_name.strip() if property_management else 'Not provided'}",
            f"Appointment type - HOA Service Plan: {'Yes' if hoa_service_plan else 'No'}",
            f"HOA Name: {hoa_name.strip() if hoa_service_plan else 'Not provided'}",
        ]
        neighborhood = lookup_neighborhood(address.strip())
        detail_lines.append(f"Neighborhood lookup: {neighborhood}")
        if notes.strip():
            detail_lines.append(f"Additional details: {notes.strip()}")
        combined_notes = "\n".join(detail_lines)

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
            "customer_notes": combined_notes,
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
