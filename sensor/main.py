from machine import ADC, Pin, reset
from umqtt.simple import MQTTClient # type: ignore
from time import sleep
import network, dht

DHT11 = dht.DHT11(Pin(22))
ldr = ADC(26)
led_rood = Pin(1, Pin.OUT)
led_groen = Pin(5, Pin.OUT)

def initialize_wifi(ssid, password):
    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)

    # Connect to the network
    wlan.connect(ssid, password)

    # Wait for Wi-Fi connection
    connection_timeout = 10
    while connection_timeout > 0:
        if wlan.status() >= 3:
            break
        connection_timeout -= 1
        print('Waiting for Wi-Fi connection...')
        sleep(1)

    # Check if connection is successful
    if wlan.status() != 3:
        return False
    else:
        print('Connection successful!')
        network_info = wlan.ifconfig()
        print('IP address:', network_info[0])
        return True

def connect_mqtt():
    try:
        client = MQTTClient(client_id="picow", server="10.150.242.104", port=1883, user="sensor", password="ad4171e8e0090da232431316")
        client.connect()
        return client
    except Exception as e:
        print('Error connecting to MQTT:', e)
        raise  # Re-raise the exception to see the full traceback

try:
    if not initialize_wifi("bletchley", "laptop!internet"):
        print('Error connecting to the network... exiting program')
    else:
        # Connect to MQTT broker, start MQTT client
        client = connect_mqtt()
        while True:
            client.publish("sensor/picow/temperatuur", str(DHT11.temperature()))
            client.publish("sensor/picow/luchtvochtigheid", str(DHT11.humidity()))
            client.publish("sensor/picow/lichtsterkte", str(ldr.read_u16()))
            sleep(300)

except Exception as e:
    print('Error:', e)
    led_groen.low()
    led_rood.high()