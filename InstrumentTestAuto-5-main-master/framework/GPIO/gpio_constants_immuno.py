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
    "unused",  # Excitation pin
    "rl_8",
    "rl_5",
    "rl_7",
    "rl_12",
    "rl_9",
    "rl_11",
    "rl_16",
    "rl_13",
    "rl_15",
    "rl_20",
    "rl_17",
    "rl_19"  # ...Pin15
]

DETECT_PIN_TO_REGISTER_LOOKUP = {
    "STRIP_DETECT": RELAY_TO_REG_LOOKUP["rl_3"],
    "SAMPLE_DETECT": RELAY_TO_REG_LOOKUP["rl_4"]
}

BLADDER_PIN_TO_REGISTER_LOOKUP = {
    "CH1_BLADDER": RELAY_TO_REG_LOOKUP["rl_6"],
    "CH2_BLADDER": RELAY_TO_REG_LOOKUP["rl_10"],
    "CH3_BLADDER": RELAY_TO_REG_LOOKUP["rl_14"],
    "CH4_BLADDER": RELAY_TO_REG_LOOKUP["rl_18"]
}
