"""
Evaluasi Materi 10 - Kontrol Jarak Jauh (Web/Mobile)
Simulasi perangkat IoT (pengganti ESP32) berbasis Python.

Fungsi:
1. Mengirim data suhu (simulasi DHT22) setiap 3 detik
2. Menerima perintah relay ("ON"/"OFF") dan mengendalikan GPIO 26 (simulasi)
3. Menerima nilai PWM (0-255) dan mengendalikan kecerahan LED di GPIO 2 (simulasi)
4. Mengirim feedback status relay dan PWM ke broker
"""

import time
import random
import threading
import paho.mqtt.client as mqtt

# ================= KONFIGURASI =================
NIM = "2410020174"  # ganti jika NIM/NPM yang diminta dosen berbeda

MQTT_BROKER = "localhost"  # Mosquitto lokal
MQTT_PORT = 1883
MQTT_CLIENT_ID = f"PythonDevice-{NIM}"

TOPIC_SUHU = f"iot/{NIM}/sensor/suhu"
TOPIC_RELAY = f"iot/{NIM}/aktuator/relay"
TOPIC_PWM = f"iot/{NIM}/aktuator/pwm"
TOPIC_STATUS_RELAY = f"iot/{NIM}/status/relay"  # feedback relay
TOPIC_STATUS_PWM = f"iot/{NIM}/status/pwm"      # feedback PWM

PIN_RELAY = 26    # GPIO relay (simulasi)
PIN_LED_PWM = 2   # GPIO LED PWM (simulasi)

INTERVAL_PUBLISH = 3  # detik

# ================= STATE GLOBAL =================
relay_state = "OFF"  # status relay saat ini
pwm_value = 0        # nilai PWM saat ini (0-255)


# ================= CALLBACK MQTT (paho-mqtt v2) =================
def on_connect(client, userdata, flags, reason_code, properties):
    if reason_code == 0:
        print("[MQTT] Terhubung ke broker")
        # Subscribe di sini supaya otomatis diulang setiap reconnect
        client.subscribe([(TOPIC_RELAY, 0), (TOPIC_PWM, 0)])
        print(f"[MQTT] Subscribe ke topik: {TOPIC_RELAY}")
        print(f"[MQTT] Subscribe ke topik: {TOPIC_PWM}")
    else:
        print(f"[MQTT] Gagal terhubung, kode: {reason_code}")


def on_message(client, userdata, msg):
    """Dipanggil setiap ada pesan pada topik yang di-subscribe."""
    global relay_state, pwm_value
    payload = msg.payload.decode("utf-8").strip()
    print(f"[MQTT] Pesan masuk [{msg.topic}]: {payload}")

    # ---------- Kontrol relay (GPIO 26) ----------
    if msg.topic == TOPIC_RELAY:
        if payload in ("ON", "1"):
            relay_state = "ON"
            print(f"[AKTUATOR] Relay GPIO {PIN_RELAY} -> HIGH (MENYALA)")
        elif payload in ("OFF", "0"):
            relay_state = "OFF"
            print(f"[AKTUATOR] Relay GPIO {PIN_RELAY} -> LOW (MATI)")
        else:
            print(f"[AKTUATOR] Perintah relay tidak dikenal: {payload}")
            return
        client.publish(TOPIC_STATUS_RELAY, relay_state, qos=0)
        print(f"[MQTT] Publish status: {TOPIC_STATUS_RELAY} -> {relay_state}")

    # ---------- Kontrol PWM LED (GPIO 2) ----------
    elif msg.topic == TOPIC_PWM:
        try:
            nilai = int(float(payload))
        except ValueError:
            print(f"[AKTUATOR] Nilai PWM bukan angka: {payload}")
            return
        if nilai < 0 or nilai > 255:
            print(f"[AKTUATOR] Nilai PWM di luar rentang 0-255: {nilai}")
            return
        pwm_value = nilai
        persen = round(pwm_value / 255 * 100)
        print(f"[AKTUATOR] LED GPIO {PIN_LED_PWM} PWM = {pwm_value}/255 (kecerahan {persen}%)")
        client.publish(TOPIC_STATUS_PWM, str(pwm_value), qos=0)
        print(f"[MQTT] Publish status: {TOPIC_STATUS_PWM} -> {pwm_value}")


def on_disconnect(client, userdata, disconnect_flags, reason_code, properties):
    print(f"[MQTT] Terputus (kode: {reason_code}). Mencoba reconnect...")


# ================= PEMBACAAN SENSOR =================
def baca_suhu():
    """Simulasi pembacaan suhu DHT22: acak sekitar 27 derajat Celsius."""
    base = 27.0
    noise = random.uniform(-2.0, 2.0)
    return round(base + noise, 1)


# ================= THREAD PUBLISH SENSOR =================
def publish_loop(client):
    """Loop terpisah untuk publish data suhu setiap INTERVAL_PUBLISH detik."""
    while True:
        suhu = baca_suhu()
        if suhu is not None:
            client.publish(TOPIC_SUHU, str(suhu), qos=0)
            print(f"[SENSOR] Publish suhu: {TOPIC_SUHU} -> {suhu} °C")
        time.sleep(INTERVAL_PUBLISH)


# ================= MAIN =================
def main():
    # paho-mqtt v2 mewajibkan menyebut versi callback
    client = mqtt.Client(
        mqtt.CallbackAPIVersion.VERSION2,
        client_id=MQTT_CLIENT_ID,
        protocol=mqtt.MQTTv311,
    )
    client.on_connect = on_connect
    client.on_message = on_message
    client.on_disconnect = on_disconnect

    # Reconnect otomatis dengan jeda 1 sampai 30 detik
    client.reconnect_delay_set(min_delay=1, max_delay=30)

    print(f"[MQTT] Menghubungkan ke {MQTT_BROKER}:{MQTT_PORT}...")
    client.connect(MQTT_BROKER, MQTT_PORT, keepalive=60)

    # Network loop berjalan di background (jangan pakai loop_forever)
    client.loop_start()
    time.sleep(1)

    publisher = threading.Thread(target=publish_loop, args=(client,), daemon=True)
    publisher.start()

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n[MAIN] Menghentikan program...")
        client.loop_stop()
        client.disconnect()


if __name__ == "__main__":
    main()
