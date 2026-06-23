'''
Created on 5 Jul 2020

@author: NickHolt

This file should not be imported directly - these constants should be access from the generic gpio_constants module
'''

from __future__ import absolute_import
from framework.GPIO.gpio_constants import RELAY_TO_REG_LOOKUP

STRIP_PIN_TO_RELAY_LOOKUP = [
    "rl_4",  # Pin1...
    "rl_3",
    "unused",
    "rl_5",
    "rl_7",
    "unused",
    "rl_8",
    "unused",
    "rl_12",
    "rl_14"  # ...Pin10
]

DETECT_PIN_TO_REGISTER_LOOKUP = {
    "STRIP_DETECT": RELAY_TO_REG_LOOKUP["rl_3"],
    "SAMPLE_DETECT": RELAY_TO_REG_LOOKUP["rl_4"],
}

BLADDER_PIN_TO_REGISTER_LOOKUP = {
    "CH1_BLADDER": RELAY_TO_REG_LOOKUP["rl_6"],
    "CH2_BLADDER": RELAY_TO_REG_LOOKUP["rl_10"],
    "CH3_BLADDER": RELAY_TO_REG_LOOKUP["rl_14"],
    "CH4_BLADDER": RELAY_TO_REG_LOOKUP["rl_18"]
}
