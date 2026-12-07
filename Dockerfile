FROM python:3.12-slim
LABEL org.opencontainers.image.source="https://github.com/j1satsuboi/firestats-map"
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY db.py import_data.py queries.py main.py heatmap.py dashboard.py ./
RUN mkdir -p /app/data
EXPOSE 8000 8501
CMD ["python", "-m", "streamlit", "run", "dashboard.py", "--server.address=0.0.0.0", "--server.headless=true"]
