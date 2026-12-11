# Blood Donation Finder App

A simple blood donor directory built with Python, Streamlit, SQLite, and Pandas.

## Features

- Home page and project overview
- Adult donor registration (18+ confirmation)
- Blood groups: A+, A-, B+, B-, AB+, AB-, O+, O-
- Search by blood group and city
- Available-donor filter
- Input validation and duplicate phone-number prevention
- Donor consent before contact details appear in search
- SQLite database storage

## Project files

```text
blood_donation_finder/
├── app.py
├── requirements.txt
├── README.md
└── .gitignore
```

## 1. Run on your computer

Install Python 3.10 or newer.

Open a terminal in this project folder and run:

```bash
python -m venv venv
```

Activate the environment:

**Windows**
```bash
venv\Scripts\activate
```

**macOS / Linux**
```bash
source venv/bin/activate
```

Install packages:

```bash
pip install -r requirements.txt
```

Start the app:

```bash
streamlit run app.py
```

Your browser should open the local app. If it does not, open the local URL printed in the terminal (usually `http://localhost:8501`).

## 2. Upload to GitHub

1. Create a new repository on GitHub, for example `blood-donation-finder`.
2. Extract this ZIP file.
3. Open a terminal inside the extracted `blood_donation_finder` folder.
4. Run:

```bash
git init
git add app.py requirements.txt README.md .gitignore
git commit -m "Create Blood Donation Finder Streamlit app"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/blood-donation-finder.git
git push -u origin main
```

Replace `YOUR-USERNAME` with your GitHub username. If GitHub asks you to authenticate, follow its sign-in instructions.

## 3. Deploy on Streamlit Community Cloud

1. Sign in at https://share.streamlit.io/ using your GitHub account.
2. Select **Create app**.
3. Choose your repository: `blood-donation-finder`.
4. Select branch: `main`.
5. Set the main file path to `app.py`.
6. Select **Deploy**.

Streamlit will install the packages listed in `requirements.txt`.

## Important database note

This starter project uses a local SQLite file named `blood_donors.db`. It is useful for learning and local testing. Streamlit Community Cloud's local filesystem should not be treated as permanent database storage: data can be lost or may not be shared reliably after restarts or redeployments. Before using this app with real donors, connect a managed database such as Supabase and implement authentication, access controls, moderation, privacy notices, and backups.

## Safety and privacy

- This is a directory, not a hospital, blood bank, emergency service, or medical screening tool.
- Donor registration is restricted in the app to people confirming they are 18 or older.
- A qualified healthcare professional or blood bank must assess donation eligibility and compatibility.
- The app does not verify a person's identity, blood group, health, or availability.
- Do not publish real donor phone numbers without informed consent.
- Use fictional sample data while demonstrating the project.
