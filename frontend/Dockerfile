FROM python:3.13-slim

WORKDIR /streamlit_site

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY streamlit_frontend.py ./streamlit_frontend.py

EXPOSE 8501

CMD ["streamlit", "run", "streamlit_frontend.py", "--server.address=0.0.0.0", "--server.port=8501"]
