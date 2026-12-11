import re
import sqlite3
from pathlib import Path
from datetime import datetime

import pandas as pd
import streamlit as st

# ------------------------------------------------------------
# Blood Donation Finder - Streamlit application
# ------------------------------------------------------------
APP_DIR = Path(__file__).resolve().parent
DB_PATH = APP_DIR / "blood_donors.db"

BLOOD_GROUPS = ["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"]
AVAILABILITY_OPTIONS = ["Available", "Not available"]

st.set_page_config(
    page_title="Blood Donation Finder",
    page_icon="🩸",
    layout="wide",
    initial_sidebar_state="expanded",
)


def get_connection():
    """Create a SQLite connection and ensure the donor table exists."""
    connection = sqlite3.connect(DB_PATH, check_same_thread=False)
    connection.row_factory = sqlite3.Row
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS donors (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT NOT NULL,
            blood_group TEXT NOT NULL,
            city TEXT NOT NULL,
            phone TEXT NOT NULL UNIQUE,
            email TEXT,
            availability TEXT NOT NULL DEFAULT 'Available',
            consent INTEGER NOT NULL DEFAULT 0,
            created_at TEXT NOT NULL
        )
        """
    )
    connection.commit()
    return connection


def clean_text(value):
    """Trim user input and collapse repeated whitespace."""
    return re.sub(r"\s+", " ", str(value or "")).strip()


def valid_phone(phone):
    """Allow digits, spaces, +, hyphens and brackets; require 7-15 digits."""
    digits = re.sub(r"\D", "", phone)
    return 7 <= len(digits) <= 15


def valid_email(email):
    if not email:
        return True
    return re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email) is not None


def add_donor(full_name, blood_group, city, phone, email, availability, consent):
    connection = get_connection()
    try:
        connection.execute(
            """
            INSERT INTO donors
            (full_name, blood_group, city, phone, email, availability, consent, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                full_name,
                blood_group,
                city,
                phone,
                email,
                availability,
                int(consent),
                datetime.now().isoformat(timespec="seconds"),
            ),
        )
        connection.commit()
        return True, "Registration completed successfully."
    except sqlite3.IntegrityError:
        return False, "This phone number is already registered. Please use the update option or another number."
    finally:
        connection.close()


def search_donors(blood_group, city, available_only=True):
    connection = get_connection()
    query = """
        SELECT full_name, blood_group, city, phone, email, availability
        FROM donors
        WHERE consent = 1
    """
    params = []

    if blood_group != "All":
        query += " AND blood_group = ?"
        params.append(blood_group)

    if city:
        query += " AND LOWER(city) LIKE LOWER(?)"
        params.append(f"%{city}%")

    if available_only:
        query += " AND availability = 'Available'"

    query += " ORDER BY city COLLATE NOCASE, full_name COLLATE NOCASE"
    rows = connection.execute(query, params).fetchall()
    connection.close()
    return pd.DataFrame([dict(row) for row in rows])


def get_statistics():
    connection = get_connection()
    total = connection.execute(
        "SELECT COUNT(*) FROM donors WHERE consent = 1"
    ).fetchone()[0]
    available = connection.execute(
        "SELECT COUNT(*) FROM donors WHERE consent = 1 AND availability = 'Available'"
    ).fetchone()[0]
    cities = connection.execute(
        "SELECT COUNT(DISTINCT city) FROM donors WHERE consent = 1"
    ).fetchone()[0]
    connection.close()
    return total, available, cities


def render_home():
    st.title("🩸 Blood Donation Finder")
    st.subheader("Connect people who need blood with willing donors.")
    st.write(
        "Use this educational directory to register as a donor or search for "
        "registered donors by blood group and city."
    )

    total, available, cities = get_statistics()
    c1, c2, c3 = st.columns(3)
    c1.metric("Registered donors", total)
    c2.metric("Available donors", available)
    c3.metric("Cities covered", cities)

    st.info(
        "Important: This app is a contact directory, not a hospital, blood bank, "
        "medical screening service, or emergency service. Always confirm donor "
        "identity, current availability, blood compatibility, and medical "
        "eligibility with a qualified healthcare professional or blood bank."
    )

    st.markdown("### How it works")
    left, right = st.columns(2)
    with left:
        st.markdown("**For donors**")
        st.write("1. Open Donor Registration.")
        st.write("2. Enter your details and select your blood group.")
        st.write("3. Give consent before your contact details appear in search.")
    with right:
        st.markdown("**For people searching**")
        st.write("1. Open Find Donors.")
        st.write("2. Select a blood group and enter a city.")
        st.write("3. Contact a listed donor and independently verify details.")


def render_registration():
    st.title("Donor Registration")
    st.write("Only adults (18+) should register. Donating blood is a personal medical decision.")

    with st.form("donor_registration_form", clear_on_submit=True):
        full_name = st.text_input("Full name *", max_chars=80)
        blood_group = st.selectbox("Blood group *", BLOOD_GROUPS)
        city = st.text_input("City *", max_chars=80, placeholder="e.g. Multan")
        phone = st.text_input("Phone number *", max_chars=25, placeholder="e.g. +92 300 1234567")
        email = st.text_input("Email (optional)", max_chars=120)
        availability = st.selectbox("Current availability", AVAILABILITY_OPTIONS)

        adult_confirm = st.checkbox("I confirm that I am 18 years old or above.")
        eligibility_confirm = st.checkbox(
            "I understand that a healthcare professional or blood bank must assess my eligibility before donation."
        )
        consent = st.checkbox(
            "I consent to showing my name, city, blood group and phone number to people using this donor search."
        )

        submitted = st.form_submit_button("Register as donor", type="primary")

    if submitted:
        name_value = clean_text(full_name)
        city_value = clean_text(city)
        phone_value = clean_text(phone)
        email_value = clean_text(email)

        errors = []
        if not name_value:
            errors.append("Full name is required.")
        if not city_value:
            errors.append("City is required.")
        if not phone_value or not valid_phone(phone_value):
            errors.append("Enter a valid phone number containing 7 to 15 digits.")
        if not valid_email(email_value):
            errors.append("Enter a valid email address or leave it blank.")
        if not adult_confirm:
            errors.append("You must confirm that you are at least 18 years old.")
        if not eligibility_confirm:
            errors.append("Please confirm that medical eligibility must be assessed by a professional.")
        if not consent:
            errors.append("Consent is required to list your contact details in donor search.")

        if errors:
            for error in errors:
                st.error(error)
        else:
            success, message = add_donor(
                name_value,
                blood_group,
                city_value,
                phone_value,
                email_value,
                availability,
                consent,
            )
            if success:
                st.success(message)
                st.caption("Your details are now listed for donor searches. Keep your availability up to date.")
            else:
                st.error(message)


def render_search():
    st.title("Find Blood Donors")
    st.write("Search the directory by blood group and city.")

    col1, col2 = st.columns(2)
    with col1:
        selected_group = st.selectbox("Required blood group", ["All"] + BLOOD_GROUPS)
    with col2:
        city_filter = st.text_input("City (optional)", placeholder="e.g. Multan")

    available_only = st.checkbox("Show only donors marked as available", value=True)
    if st.button("Search donors", type="primary"):
        results = search_donors(selected_group, clean_text(city_filter), available_only)
        if results.empty:
            st.warning("No matching donors were found. Try another city or blood group.")
        else:
            st.success(f"Found {len(results)} matching donor(s).")
            st.dataframe(
                results,
                use_container_width=True,
                hide_index=True,
                column_config={
                    "full_name": st.column_config.TextColumn("Donor name"),
                    "blood_group": st.column_config.TextColumn("Blood group"),
                    "city": st.column_config.TextColumn("City"),
                    "phone": st.column_config.TextColumn("Phone"),
                    "email": st.column_config.TextColumn("Email"),
                    "availability": st.column_config.TextColumn("Availability"),
                },
            )
            st.caption(
                "Contact details are shown only for donors who gave consent. "
                "Confirm all details independently before making arrangements."
            )


def render_about():
    st.title("About This Project")
    st.markdown(
        """
        **Blood Donation Finder** is a Python and Streamlit project backed by SQLite.

        **Technology used**
        - Python
        - Streamlit for the web interface
        - SQLite for local database storage
        - Pandas for displaying search results

        **Privacy and safety**
        - Contact details are included in search only after donor consent.
        - Registration is limited to adults aged 18 or above.
        - Medical eligibility is not determined by this application.
        - Do not enter real personal information into a public demo.
        - This app does not verify identities, blood groups, or donor availability.
        """
    )
    st.warning(
        "Deployment note: SQLite is suitable for a classroom demonstration. "
        "On Streamlit Community Cloud, local files may not provide reliable "
        "long-term or shared persistence across restarts/redeployments. For a "
        "real public service, use a managed database (for example, Supabase), "
        "secure authentication, moderation, privacy controls, and a tested backup plan."
    )


def main():
    with st.sidebar:
        st.title("🩸 Blood Finder")
        page = st.radio(
            "Navigation",
            ["Home", "Donor Registration", "Find Donors", "About"],
        )
        st.divider()
        st.caption("Educational project • Verify all information independently")

    if page == "Home":
        render_home()
    elif page == "Donor Registration":
        render_registration()
    elif page == "Find Donors":
        render_search()
    else:
        render_about()


if __name__ == "__main__":
    main()
