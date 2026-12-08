# Insurance Premium Predictor

A small web application that estimates an insurance premium category from a user's profile. It consists of a FastAPI prediction API and a Streamlit form. The API derives features such as BMI, age group, lifestyle risk, and city tier before passing them to the bundled scikit-learn model.

## Features

- Predicts a premium category and returns the model's confidence and class probabilities.
- Validates request data with Pydantic.
- Provides a browser-based Streamlit form for entering profile details.
- Includes a health endpoint that reports whether the model loaded.

## Requirements

- Python 3.13 (the included dependency lock list and Dockerfile target Python 3.13)
- The bundled model artifact at `model/model.pkl`

## Run locally

From the project root, create and activate a virtual environment, then install dependencies:

```bash
python -m venv .venv
```

On Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

On macOS or Linux:

```bash
source .venv/bin/activate
pip install -r requirements.txt
```

Start the API in one terminal:

```bash
uvicorn app:app --reload
```

The API is available at `http://127.0.0.1:8000`. Interactive API documentation is at `http://127.0.0.1:8000/docs`.

Start the Streamlit interface in a second terminal:

```bash
streamlit run streamlit_frontend.py
```

The interface calls `http://127.0.0.1:8000/predict` by default. Set `PREDICTION_API_URL` if the API is hosted elsewhere. For example, in PowerShell:

```powershell
$env:PREDICTION_API_URL = "http://127.0.0.1:8000/predict"
streamlit run streamlit_frontend.py
```

## Run the API with Docker

Build and start the API container from the project root:

```bash
docker build -t insurance-premium-predictor .
docker run --rm -p 8000:8000 insurance-premium-predictor
```

This container runs the API only. Run the Streamlit interface on the host using the local instructions above, or build a separate frontend container and set `PREDICTION_API_URL` to the API service address.

## API

### `GET /`

Returns a short service welcome message.

### `GET /health`

Returns the service status, model version, and whether the model loaded successfully.

### `POST /predict`

Provide a JSON body with these fields:

| Field | Type | Constraints / values |
| --- | --- | --- |
| `age` | integer | Greater than 0 and less than 120 |
| `weight` | number | Greater than 0, in kilograms |
| `height` | number | Greater than 0, in metres |
| `income_lpa` | number | Greater than 0, annual income in lakhs per annum |
| `smoker` | boolean | `true` or `false` |
| `city` | string | City name; trimmed and title-cased by the API |
| `occupation` | string | `retired`, `freelancer`, `student`, `government_job`, `business_owner`, `unemployed`, or `private_job` |

Example request:

```json
{
  "age": 35,
  "weight": 72,
  "height": 1.75,
  "income_lpa": 12,
  "smoker": false,
  "city": "Pune",
  "occupation": "private_job"
}
```

The response contains a `response` object with `predicted_category`, `confidence`, and `class_probabilities`. The category labels and probabilities depend on the bundled model.

## Derived model inputs

The API computes these values from the request:

- **BMI:** weight divided by height squared.
- **Age group:** `young` (under 25), `adult` (25–44), `middle_aged` (45–59), or `senior` (60 and older).
- **Lifestyle risk:** `high` when the person smokes and BMI is over 30; `medium` when they smoke or BMI is over 25; otherwise `low`.
- **City tier:** tier 1 and tier 2 cities are listed in `config/city_tier.py`; all other cities are assigned tier 3.

## Project layout

```text
app.py                    FastAPI application and API routes
streamlit_frontend.py     Streamlit user interface
model/predict.py          Loads the model and formats predictions
model/model.pkl           Bundled trained model artifact
schema/user_input.py      Request validation and derived features
schema/predictionModel.py Prediction response schema
config/city_tier.py       Tier 1 and tier 2 city lists
requirements.txt          Pinned Python dependencies
Dockerfile                Container configuration
```

## Model artifact

The application loads `model/model.pkl` when the API starts.

