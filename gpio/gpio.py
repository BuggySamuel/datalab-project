# De Pi: een led op GPIO17 via MQTT, en een knop op GPIO26
import os
from datetime import timedelta
import gpiod # type: ignore
from gpiod.line import Bias, Direction, Edge, Value # type: ignore
import paho.mqtt.client as mqtt

LED, KNOP = 17, 26 # GPIO-nummers, niet de pinnummers
pinnen = gpiod.request_lines("/dev/gpiochip0", consumer="gpio", config={
    LED: gpiod.LineSettings(direction=Direction.OUTPUT),
    KNOP: gpiod.LineSettings(direction=Direction.INPUT, bias=Bias.PULL_UP,
        edge_detection=Edge.FALLING, debounce_period=timedelta(milliseconds=50)),
})

def na_verbinden(client, userdata, flags, reden, properties):
    print("Verbinden met de broker:", reden)
    client.subscribe("pi/led")

def bij_bericht(client, userdata, bericht):
    aan = bericht.payload == b"aan"
    pinnen.set_value(LED, Value.ACTIVE if aan else Value.INACTIVE)
    print("led", "aan" if aan else "uit")

client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
client.username_pw_set("pi", os.environ["MQTT_PI_WACHTWOORD"])
client.on_connect = na_verbinden
client.on_message = bij_bericht
client.connect("mosquitto", 1883)   # de broker, op zijn servicenaam
client.loop_start()

while True:
    for gebeurtenis in pinnen.read_edge_events():   # wacht op de knop
        print("knop ingedrukt")
        client.publish("pi/knop", "ingedrukt")