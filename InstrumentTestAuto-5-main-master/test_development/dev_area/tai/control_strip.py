""" Basic script to manually set strip LEDs to specific values

This requires an immuno board, and an electronic strip, but does not require a meter.

Simple isolated example of strip control, and a tool for setting LEDs quickly when
 investigating directly on a rig.
"""

from __future__ import absolute_import
import sys
import time

from framework.GPIO.strip_ctrl import StripCtrl
from framework.GPIO.gpio_constants import LED_LOOKUP


CHANNEL_INDICES = [0,1,2,3]
LED_POSITIONS = ["LED_{}".format(x) for x in CHANNEL_INDICES]

STRIP = StripCtrl()


def set_led_value(positions, value):
    if type(positions) is not list:
        positions = [positions]

    for pos in positions:
        STRIP.write_pot(LED_LOOKUP[pos], value)


# type check
values = [int(x) for x in sys.argv[1:]]

for val in values:
    time.sleep(2)
    set_led_value(LED_POSITIONS, int(val))
