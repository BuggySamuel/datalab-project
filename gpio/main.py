import os
import I2C_LCD_driver
import gpiod # type: ignore
import paho.mqtt.client as mqtt
from time import strftime, sleep, time
from datetime import timedelta
from gpiod.line import Bias, Direction, Edge, Value # type: ignore

lcd = I2C_LCD_driver.lcd()
strategie = "nul op meter"
niveau = 60
status = "laden"

lcd.lcd_display_string(f"{status}, {niveau}%", 1, 0)
lcd.lcd_display_string(strategie, 2, 0)

LED, KNOP = 17, 26 # GPIO-nummers, niet de pinnummers
pinnen = gpiod.request_lines("/dev/gpiochip0", consumer="gpio", config={
    LED: gpiod.LineSettings(direction=Direction.OUTPUT),
    KNOP: gpiod.LineSettings(direction=Direction.INPUT, bias=Bias.PULL_UP,
        edge_detection=Edge.FALLING, debounce_period=timedelta(milliseconds=50)),
})

def na_verbinden(client, userdata, flags, reden, properties):
    print("Verbinden met de broker:", reden)
    client.subscribe("batterij/#", "energie/#")

def bij_bericht(client, userdata, bericht):
    print(f"{bericht.topic}, {bericht.payload}")
    if bericht.topic == "batterij/strategie":
        strategie = str(bericht.payload).replace("'", "").replace("b", "")
        lcd.lcd_clear()
        print(f"laadstrategie is nu {strategie}")
        lcd.lcd_display_string(f"{status}, {niveau}%", 1, 0)
        lcd.lcd_display_string(str(bericht.payload).replace("'", "").replace("b", ""), 2, 0)

client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
client.username_pw_set("pi", os.environ["MQTT_WACHTWOORD"])
client.on_connect = na_verbinden
client.on_message = bij_bericht
client.connect("mosquitto", 1883)   # de broker, op zijn servicenaam
client.loop_start()

last = time()

while True:
    if time() - last >  5:
        if status == "laden" and niveau <= 80:
            niveau += 1
            lcd.lcd_display_string(f"{status}, {niveau}%", 1, 0)
            client.publish("batterij/niveau", niveau, 0, True)
        elif status == "ontladen" and niveau >= 20:
            niveau -= 1
            lcd.lcd_display_string(f"{status}, {niveau}%", 1, 0)
            client.publish("batterij/niveau", niveau, 0, True)
        last = time()
