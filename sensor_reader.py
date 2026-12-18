import spidev
import time
import board
import adafruit_dht
import adafruit_bh1750
from inference import predict_deficit
from actuator import water_pump
from actuator import relay
relay.off()


# --- 1. Setup Soil Sensor (SPI) ---
spi = spidev.SpiDev()
spi.open(0, 0)
spi.max_speed_hz = 1350000

def read_adc(channel):
    if channel < 0 or channel > 7:
        return -1
    adc = spi.xfer2([1, (8 + channel) << 4, 0])
    data = ((adc[1] & 3) << 8) + adc[2]
    return data

def get_soil_moisture_percent():
    raw = read_adc(0)
    dry_value = 836.0
    wet_value = 290.0
    percent = (dry_value - raw) / (dry_value - wet_value) * 100.0
    if percent > 100: percent = 100.0
    if percent < 0: percent = 0.0
    return round(percent, 1)

print("SPI ok")

# --- 2. Setup DHT22 (GPIO) ---
dht_device = adafruit_dht.DHT22(board.D4)
print("DHT ok")

# --- 3. Setup BH1750 (I2C) ---
i2c = board.I2C()
bh_sensor = adafruit_bh1750.BH1750(i2c)
print("BH1750 ok")

def read_light_lux():
    return round(bh_sensor.lux, 1)

# --- 4. Main Loop ---
if __name__ == "__main__":
    print("Starting CropSense Sensor Reader (Ctrl+C to stop)...")
    try:
        while True:
            try:
                moisture = get_soil_moisture_percent()
                temp = dht_device.temperature
                hum = dht_device.humidity
                light = read_light_lux()

                print(f"Moisture: {moisture}% | Temp: {temp}°C | Hum: {hum}% | Light: {light} Lux")

                predicted = predict_deficit({
                    "Soil_Moisture": moisture,
                    "Ambient_Temperature": temp,
                    "Humidity": hum,
                    "Light_Intensity": light,
                })
                print(f"Predicted deficit: {predicted:.2f} pct")

                if predicted > 2.0:
                    seconds = min(predicted * 2.0, 10.0)
                    water_pump(seconds)
                    print(f"Watered for {seconds:.1f}s")

            except (RuntimeError, OverflowError):
                pass  # DHT read failure, skip this cycle

            time.sleep(2.0)

    except KeyboardInterrupt:
        spi.close()
        print("\nSensor reader stopped.")