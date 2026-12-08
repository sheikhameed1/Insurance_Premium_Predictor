import os

import requests
import streamlit as st

PREDICTION_API_URL = os.getenv(
    "PREDICTION_API_URL", "http://127.0.0.1:8000/predict"
).rstrip("/")
API_BASE_URL = (
    PREDICTION_API_URL[: -len("/predict")]
    if PREDICTION_API_URL.endswith("/predict")
    else PREDICTION_API_URL
)
PREDICTION_API_URL = f"{API_BASE_URL}/predict"

st.set_page_config(page_title="Insurance Premium Predictor", page_icon="🛡️")
st.title("Insurance Premium Predictor")
st.write("Enter your details to estimate your insurance premium category.")

occupations = [
    "private_job",
    "government_job",
    "business_owner",
    "freelancer",
    "student",
    "unemployed",
    "retired",
]


@st.cache_data(ttl=3600)
def load_cities():
    response = requests.get(f"{API_BASE_URL}/cities", timeout=10)
    response.raise_for_status()
    payload = response.json()

    if not isinstance(payload, dict) or not isinstance(payload.get("cities"), list):
        raise ValueError("The cities API response must contain a 'cities' list.")

    return sorted({city for city in payload["cities"] if isinstance(city, str)})


try:
    cities = load_cities()
except requests.exceptions.RequestException as error:
    st.error(f"Could not load cities from the prediction API: {error}")
    st.stop()
except ValueError as error:
    st.error(f"The prediction API returned an invalid cities response: {error}")
    st.stop()

with st.form("premium_prediction_form"):
    age = st.number_input("Age", min_value=1, max_value=119, value=30, step=1)
    weight = st.number_input("Weight (kg)", min_value=1.0, value=70.0, step=1.0)
    height = st.number_input(
        "Height (metres)", min_value=0.5, max_value=2.5, value=1.70, step=0.01,
        format="%.2f",
    )
    income_lpa = st.number_input(
        "Annual income (LPA)", min_value=0.1, value=10.0, step=0.5,
        help="Enter your annual income in lakhs per annum.",
    )
    smoker = st.selectbox(
        "Do you smoke?", options=[False, True],
        format_func=lambda value: "Yes" if value else "No",
    )
    occupation = st.selectbox("Occupation", options=occupations)
    city_choice = st.selectbox("City", options=cities + ["Other"])
    city = st.text_input("Enter your city") if city_choice == "Other" else city_choice

    submitted = st.form_submit_button("Predict premium", type="primary")

if submitted:
    if not city.strip():
        st.error("Please enter your city.")
    else:
        input_data = {
            "age": int(age),
            "weight": float(weight),
            "height": float(height),
            "income_lpa": float(income_lpa),
            "smoker": smoker,
            "city": city,
            "occupation": occupation,
        }

        try:
            response = requests.post(PREDICTION_API_URL, json=input_data, timeout=30)
            response.raise_for_status()
            result = response.json()
            prediction = result.get("response", result)
            category = prediction.get(
                "predicted_category", prediction.get("Predicted_category")
            )

            if category is None:
                st.error("The API response did not include a predicted category.")
            else:
                st.subheader("Prediction")
                st.success(f"Estimated premium category: **{category}**")

                confidence = prediction.get("confidence")
                if confidence is not None:
                    st.metric("Model confidence", f"{confidence:.2%}")

                probabilities = prediction.get("class_probabilities")
                if probabilities:
                    with st.expander("See probabilities for each category"):
                        for label, probability in probabilities.items():
                            st.write(f"**{label}:** {probability:.1%}")
        except requests.exceptions.ConnectionError:
            st.error(f"Could not connect to the prediction API at {PREDICTION_API_URL}.")
        except requests.exceptions.Timeout:
            st.error("The prediction API took too long to respond. Please try again.")
        except requests.exceptions.HTTPError as error:
            st.error(f"API error: {error.response.status_code} - {error.response.text}")
        except requests.exceptions.RequestException as error:
            st.error(f"Could not complete the prediction request: {error}")
        except ValueError:
            st.error("The prediction API returned an invalid response.")
