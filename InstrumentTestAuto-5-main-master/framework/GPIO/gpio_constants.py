'''

Contains the constants used by the GPIO SYSTEM

'''
from __future__ import absolute_import
from framework.config.system import CONFIG
from framework.GPIO.GPIO import LOGGING

interface_board = 'not_set'

try:
    interface_board = CONFIG.get('CONFIG_VERSION', 'interface_board')
except:
    LOGGING.error('ERROR: Interface Board not specified by config, quitting!')
    raise

CI_MAIN_BOARD_PRESENT = CONFIG.getboolean('CONFIG_VERSION', 'CI_MAIN_BOARD')


OHCT_CALIBRATION_OFFSET = CONFIG.getint('GPIO_CONSTANTS', 'OHCT_CALIBRATION_OFFSET')
NFC_CARD_POSITIONS = CONFIG.get_list('GPIO_CONSTANTS', 'NFC_CARD_POSITIONS')
OHCT_POSITIONS = CONFIG.get_list('GPIO_CONSTANTS', 'OHCT_POSITIONS')
OHCT_SAFETY_RANGE = list(range(200, 600))


POWER_OFF_PRESS_DURATION = 11
POWER_ON_PRESS_DURATION = 1

SDI = CONFIG.getint('INPUT_PI_PINS', 'SDI')
RCLK = CONFIG.getint('INPUT_PI_PINS', 'RCLK')
SRCLK = CONFIG.getint('INPUT_PI_PINS', 'SRCLK')

PWR_SWITCH = CONFIG.getint('INPUT_PI_PINS', 'PWR_SWITCH')
DOOR_SWITCH = CONFIG.getint('INPUT_PI_PINS', 'DOOR_SWITCH')

NUMBER_OF_REGISTERS = 4
BITS_PER_REGISTER = 8
NUM_REGISTER_BITS = (NUMBER_OF_REGISTERS * BITS_PER_REGISTER)

RELAY_PIN_RANGE = list(range(NUM_REGISTER_BITS - 8))
LED_PIN_RANGE = list(range(24, 28))
LED_SAMPLE_PIN_RANGE = list(range(24, 27))

RELAY_TO_REG_LOOKUP = {"rl_1": 0,
                       "rl_2": 1,
                       "rl_3": 2,
                       "rl_4": 3,
                       "rl_5": 4,
                       "rl_6": 5,
                       "rl_7": 6,
                       "rl_8": 7,
                       "rl_9": 8,
                       "rl_10": 9,
                       "rl_11": 10,
                       "rl_12": 11,
                       "rl_13": 12,
                       "rl_14": 13,
                       "rl_15": 14,
                       "rl_16": 15,
                       "rl_17": 16,
                       "rl_18": 17,
                       "rl_19": 18,
                       "rl_20": 19,
                       "rl_21": 20,
                       "unused": False}

POWER_RELAY=RELAY_TO_REG_LOOKUP["rl_1"]
DOOR_RELAY=RELAY_TO_REG_LOOKUP["rl_2"]
STM32_RELAY=RELAY_TO_REG_LOOKUP["rl_21"]

APPLICATION_RTS_LISTEN = CONFIG.getint('INPUT_PI_PINS', 'application_rts_listen')
MODULE_CTS_TOGGLE = CONFIG.getint('INPUT_PI_PINS', 'module_cts_toggle')


DEBUG_IO_CI_RUNNING = CONFIG.getint('INPUT_PI_PINS', 'TP12')        # TP12 = CI run is active, HIGH = ACTIVE
DEBUG_IO_CI_FAILED = CONFIG.getint('INPUT_PI_PINS', 'TP13')         # TP13 = a failure on the CI run, HIGH = FAILED
DEBUG_IO_CI_DEBUG_EVENT = CONFIG.getint('INPUT_PI_PINS', 'TP15')    # TP15 = a event requiring debug, for use as
                                                                    # required to signal an event. HIGH = EVENT


# Map available LEDs to GPIO port number
LED_LOOKUP = {
    "LED_0": LED_PIN_RANGE[0],
    "LED_1": LED_PIN_RANGE[1],
    "LED_2": LED_PIN_RANGE[2],
    "LED_3": LED_PIN_RANGE[3]
}

CHANNEL_1_FLAG = 1
CHANNEL_2_FLAG = 2
CHANNEL_3_FLAG = 4
CHANNEL_4_FLAG = 8

MAX_CHANNEL_POSITION = 3
MIN_CHANNEL_POSITION = 0

CONFIGURABLE_PIN_TABLE_OFFSET = 1

if interface_board == 'inr':
    from .gpio_constants_inr import ( STRIP_PIN_TO_RELAY_LOOKUP, DETECT_PIN_TO_REGISTER_LOOKUP,      # @UnusedImport
                                     BLADDER_PIN_TO_REGISTER_LOOKUP )                               # @UnusedImport
elif interface_board == 'immuno':
    from .gpio_constants_immuno import ( STRIP_PIN_TO_RELAY_LOOKUP, DETECT_PIN_TO_REGISTER_LOOKUP,   # @Reimport @UnusedImport
                                        BLADDER_PIN_TO_REGISTER_LOOKUP )                            # @Reimport @UnusedImport
