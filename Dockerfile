FROM python:3.11-slim

# ── System deps ──
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl wget tar xz-utils ca-certificates \
    && rm -rf /var/lib/apt/lists/*

# ── Install arduino-cli ──
RUN curl -fsSL https://raw.githubusercontent.com/arduino/arduino-cli/master/install.sh \
    | BINDIR=/usr/local/bin sh

# ── Configure arduino-cli ──
RUN arduino-cli config init
RUN arduino-cli config set board_manager.additional_urls \
    "https://arduino.esp8266.com/stable/package_esp8266com_index.json,https://raw.githubusercontent.com/espressif/arduino-esp32/gh-pages/package_esp32_index.json"

# ── Install board cores (this takes a while on first build) ──
RUN arduino-cli core update-index
RUN arduino-cli core install arduino:avr
RUN arduino-cli core install esp8266:esp8266
RUN arduino-cli core install esp32:esp32

# ── Python deps ──
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# ── App code ──
COPY . .

# ── Run ──
EXPOSE 10000
ENV PORT=10000
CMD gunicorn --bind 0.0.0.0:$PORT --timeout 180 --workers 2 app:app
