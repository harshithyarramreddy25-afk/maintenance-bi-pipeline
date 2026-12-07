FROM python:3.13-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Build the data and the warehouse inside the image
RUN python data/generate_data.py && python etl/etl.py

ENV HOST=0.0.0.0
ENV DASH_DEBUG=0
EXPOSE 8050

CMD ["python", "-m", "app.app"]
