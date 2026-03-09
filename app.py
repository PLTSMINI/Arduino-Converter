import os, subprocess, tempfile, shutil, glob, zipfile, json
from flask import Flask, request, jsonify, send_file, render_template
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 5 * 1024 * 1024  # 5MB max upload

ARDUINO_CLI = shutil.which("arduino-cli") or "/usr/local/bin/arduino-cli"

BOARDS = {
    "uno":       {"fqbn": "arduino:avr:uno",          "label": "Arduino Uno"},
    "nano":      {"fqbn": "arduino:avr:nano",          "label": "Arduino Nano"},
    "nano_old":  {"fqbn": "arduino:avr:nano:cpu=atmega168", "label": "Arduino Nano (Old Bootloader)"},
    "mega":      {"fqbn": "arduino:avr:mega",          "label": "Arduino Mega 2560"},
    "mega1280":  {"fqbn": "arduino:avr:mega:cpu=atmega1280", "label": "Arduino Mega 1280"},
    "pro_mini_5v": {"fqbn": "arduino:avr:pro:cpu=16MHzatmega328", "label": "Arduino Pro Mini 5V 16MHz"},
    "pro_mini_3v": {"fqbn": "arduino:avr:pro:cpu=8MHzatmega328",  "label": "Arduino Pro Mini 3.3V 8MHz"},
    "leonardo":  {"fqbn": "arduino:avr:leonardo",      "label": "Arduino Leonardo"},
    "micro":     {"fqbn": "arduino:avr:micro",          "label": "Arduino Micro"},
    "esp8266":   {"fqbn": "esp8266:esp8266:generic",   "label": "ESP8266 Generic"},
    "nodemcu":   {"fqbn": "esp8266:esp8266:nodemcuv2", "label": "NodeMCU 1.0 (ESP-12E)"},
    "wemos_d1":  {"fqbn": "esp8266:esp8266:d1_mini",   "label": "Wemos D1 Mini"},
    "esp32":     {"fqbn": "esp32:esp32:esp32",          "label": "ESP32 Dev Module"},
    "esp32s2":   {"fqbn": "esp32:esp32:esp32s2",        "label": "ESP32-S2"},
    "esp32s3":   {"fqbn": "esp32:esp32:esp32s3",        "label": "ESP32-S3"},
    "esp32c3":   {"fqbn": "esp32:esp32:esp32c3",        "label": "ESP32-C3"},
}

@app.route("/")
def index():
    return render_template("index.html", boards=BOARDS)

@app.route("/compile", methods=["POST"])
def compile_code():
    if "file" not in request.files:
        return jsonify({"ok": False, "error": "Tidak ada file yang dikirim."}), 400

    f = request.files["file"]
    board_key = request.form.get("board", "uno")

    if not f.filename:
        return jsonify({"ok": False, "error": "Nama file kosong."}), 400

    filename = secure_filename(f.filename)
    if not filename.endswith(".ino"):
        return jsonify({"ok": False, "error": "File harus berformat .ino"}), 400

    if board_key not in BOARDS:
        return jsonify({"ok": False, "error": "Board tidak dikenal."}), 400

    fqbn = BOARDS[board_key]["fqbn"]
    sketch_name = filename[:-4]  # remove .ino

    tmpdir = tempfile.mkdtemp()
    try:
        # Arduino-cli requires sketch folder name == sketch file name
        sketch_dir = os.path.join(tmpdir, sketch_name)
        os.makedirs(sketch_dir)
        sketch_path = os.path.join(sketch_dir, filename)
        f.save(sketch_path)

        out_dir = os.path.join(tmpdir, "build")
        os.makedirs(out_dir)

        cmd = [
            ARDUINO_CLI, "compile",
            "--fqbn", fqbn,
            "--output-dir", out_dir,
            "--warnings", "default",
            sketch_dir
        ]

        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=120
        )

        if result.returncode != 0:
            err = result.stderr or result.stdout or "Kompilasi gagal."
            # Clean up common noise from error output
            clean_err = "\n".join(
                line for line in err.splitlines()
                if not line.startswith("Downloading") and
                   not line.startswith("Installing") and
                   "arduino-cli" not in line.lower()
            )
            return jsonify({"ok": False, "error": clean_err.strip() or err.strip()}), 200

        # Find output files
        bin_files = (
            glob.glob(os.path.join(out_dir, "*.bin")) +
            glob.glob(os.path.join(out_dir, "*.hex")) +
            glob.glob(os.path.join(out_dir, "*.elf"))
        )

        if not bin_files:
            return jsonify({"ok": False, "error": "File output tidak ditemukan setelah kompilasi."}), 200

        # If multiple files, zip them
        if len(bin_files) == 1:
            out_path = bin_files[0]
            out_name = os.path.basename(out_path)
            return send_file(
                out_path,
                as_attachment=True,
                download_name=out_name,
                mimetype="application/octet-stream"
            )
        else:
            zip_path = os.path.join(tmpdir, f"{sketch_name}_output.zip")
            with zipfile.ZipFile(zip_path, "w") as zf:
                for bf in bin_files:
                    zf.write(bf, os.path.basename(bf))
            return send_file(
                zip_path,
                as_attachment=True,
                download_name=f"{sketch_name}_output.zip",
                mimetype="application/zip"
            )

    except subprocess.TimeoutExpired:
        return jsonify({"ok": False, "error": "Timeout: Kompilasi terlalu lama (>120 detik)."}), 200
    except Exception as e:
        return jsonify({"ok": False, "error": f"Server error: {str(e)}"}), 500
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)

@app.route("/boards")
def get_boards():
    return jsonify(BOARDS)

@app.route("/health")
def health():
    cli_ok = os.path.exists(ARDUINO_CLI) or bool(shutil.which("arduino-cli"))
    return jsonify({"status": "ok", "arduino_cli": cli_ok})

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)
