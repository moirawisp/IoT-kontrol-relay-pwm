# Dashboard Node-RED untuk Kontrol Relay dan Monitoring Suhu

Evaluasi Materi 10 - Kontrol Jarak Jauh (Web/Mobile)
Mata Kuliah Pemrograman Internet of Things (SIF1502)

Proyek mini ini membuat dashboard Node-RED yang menampilkan suhu, mengontrol relay (ON/OFF), dan mengatur kecerahan LED lewat slider PWM (0-255). Perangkat ESP32 disimulasikan dengan skrip Python yang berkomunikasi lewat broker Mosquitto lokal.

## Arsitektur

```
Python (pengganti ESP32)  <-->  Mosquitto (localhost:1883)  <-->  Node-RED Dashboard (/ui)
```

- Uplink: Python mengirim suhu tiap 3 detik, Node-RED menampilkannya di gauge.
- Downlink: switch dan slider di dashboard mengirim perintah, Python menerima dan mengeksekusinya.
- Feedback: Python mengirim status relay dan PWM kembali, dan ditampilkan di dashboard.

## Topik MQTT

| Fungsi | Topik | Arah | Payload |
|---|---|---|---|
| Suhu | `iot/2410020174/sensor/suhu` | Python ke Node-RED | angka, contoh `27.5` |
| Relay | `iot/2410020174/aktuator/relay` | Node-RED ke Python | `ON` atau `OFF` |
| PWM | `iot/2410020174/aktuator/pwm` | Node-RED ke Python | angka 0 sampai 255 |
| Status relay | `iot/2410020174/status/relay` | Python ke Node-RED | `ON` atau `OFF` |
| Status PWM | `iot/2410020174/status/pwm` | Python ke Node-RED | angka 0 sampai 255 |

## Isi Repositori

| File | Keterangan |
|---|---|
| `flow-kontrol-relay-pwm.json` | Hasil ekspor flow Node-RED |
| `iot_device.py` | Kode Python pengganti ESP32 |
| `dashboard.png` | Screenshot dashboard yang berjalan |
| `demo.mp4` | Video demo kontrol dari dashboard ke perangkat |

## Spesifikasi Perangkat (Simulasi)

- Suhu dikirim setiap 3 detik (simulasi sensor DHT22).
- Relay dikendalikan di GPIO 26. Perintah `ON` membuat GPIO HIGH dan `OFF` membuat GPIO LOW.
- LED dikendalikan dengan PWM di GPIO 2. Nilai 0 sampai 255 diubah menjadi persentase kecerahan.
- Perintah yang tidak valid (misalnya `BLAH`, PWM `300`, atau PWM `abc`) ditolak dan status tidak berubah.

Karena dijalankan di komputer tanpa ESP32 fisik, aksi GPIO ditampilkan sebagai teks di terminal.

## Cara Menjalankan

Kebutuhan: Mosquitto, Node.js, Node-RED, palet `node-red-dashboard`, Python 3, dan `paho-mqtt` (`pip install paho-mqtt`).

1. Jalankan Mosquitto (`net start mosquitto` di Command Prompt Administrator). Pastikan `mosquitto.conf` berisi `listener 1883` dan `allow_anonymous true`.
2. Jalankan Node-RED dengan perintah `node-red`.
3. Di Node-RED, buka menu Import, pilih `flow-kontrol-relay-pwm.json`, lalu klik Deploy.
4. Jalankan perangkat simulasi:
   ```
   python iot_device.py
   ```
5. Buka dashboard di `http://localhost:1880/ui`, lalu buka tab **Kontrol Relay & PWM**.

## Pengujian

1. Gauge suhu berubah tiap 3 detik.
2. Klik switch Relay. Terminal Python menampilkan `Relay GPIO 26 -> HIGH` dan teks Status Relay berubah menjadi `ON`.
3. Geser slider PWM. Terminal Python menampilkan nilai PWM dan persentase kecerahan, dan teks Status PWM mengikuti.
4. Uji dari luar dashboard:
   ```
   mosquitto_pub -h localhost -t "iot/2410020174/aktuator/relay" -m "OFF"
   mosquitto_pub -h localhost -t "iot/2410020174/aktuator/pwm" -m "128"
   ```

## Screenshot
<img width="1351" height="501" alt="dashboard" src="https://github.com/user-attachments/assets/3c008616-e33e-4e7a-ba83-b0bf3f35d3b0" />



## Video Demo

[Klik di sini untuk menonton video demo](https://github.com/moirawisp/IoT-kontrol-relay-pwm/raw/main/demo.mp4)
