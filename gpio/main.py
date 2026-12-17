import os, I2C_LCD_driver, gpiod, paho.mqtt.client as mqtt # type: ignore
from time import strftime, sleep
from datetime import timedelta
from gpiod.line import Bias, Direction, Edge, Value # type: ignore

lcd = I2C_LCD_driver.lcd()


lcd.lcd_display_string("Hour: %s" %strftime("%H:%M:%S"), 1)
lcd.lcd_display_string("Date: %s" %strftime("%m/%d/%Y"), 2)
lcd.lcd_display_string("")

LED, KNOP = 17, 26 # GPIO-nummers, niet de pinnummers
pinnen = gpiod.request_lines("/dev/gpiochip0", consumer="gpio", config={
    LED: gpiod.LineSettings(direction=Direction.OUTPUT),
    KNOP: gpiod.LineSettings(direction=Direction.INPUT, bias=Bias.PULL_UP,
        edge_detection=Edge.FALLING, debounce_period=timedelta(milliseconds=50)),
})

def na_verbinden(client, userdata, flags, reden, properties):
    print("Verbinden met de broker:", reden)
    client.subscribe("baterij/#")

def bij_bericht(client, userdata, bericht):
    if bericht.topic == b"baterij/niveau":
        lcd.lcd_display_string(bericht.payload, 8)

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