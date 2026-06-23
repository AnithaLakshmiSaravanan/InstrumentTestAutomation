from __future__ import absolute_import
import os

from framework.decorators.gpio_decorators import ci_main_board_present
from framework.GPIO.gpio_constants import CI_MAIN_BOARD_PRESENT
from framework.GPIO.common import GpioSingleton
from framework.logger.logger import get_logger
from framework.config.system import CONFIG
from framework.GPIO.gpio_constants import (
    OHCT_CALIBRATION_OFFSET,
    OHCT_SAFETY_RANGE,
    OHCT_POSITIONS
)

# ---- SAFE IMPORT (NO CRASH ON PC) ----
try:
    from Adafruit_PCA9685 import PCA9685
except Exception:
    PCA9685 = None


FILE_LOCATION = os.path.join(CONFIG.log_location, __name__ + '.log')
LOGGING = get_logger(__name__, file_location=FILE_LOCATION)


class ServoDriver(GpioSingleton):
    """
    Servo driver for CI Main Board (SAFE PC MODE ENABLED)
    """

    def __init__(self):
        if super(ServoDriver, self).__init__():
            self.pwm = None

            # Only initialize hardware if available
            if self.ci_board_present and PCA9685 is not None:
                try:
                    self.pwm = PCA9685()
                    self.pwm.set_pwm_freq(60)
                except Exception as e:
                    LOGGING.warning(f"PCA9685 init failed: {e}")
                    self.pwm = None
            else:
                LOGGING.info("ServoDriver running in NO-HARDWARE mode")

    @ci_main_board_present
    def set_filter_to_absolute_position(self, pos):
        if self.pwm is None:
            LOGGING.info("Skipping servo: hardware not available")
            return
        self.pwm.set_pwm(1, 0, pos)

    @ci_main_board_present
    def set_OHCT_to_index(self, index):

        try:
            position = int(index)
        except Exception:
            LOGGING.warning(f'INVALID INDEX "{index}" FOR OHCT FILTER')
            return

        if not self.pwm:
            LOGGING.info("Skipping OHCT move: no hardware")
            return

        position = OHCT_CALIBRATION_OFFSET + OHCT_POSITIONS[position - 1]

        if position in OHCT_SAFETY_RANGE:
            self.pwm.set_pwm(1, 0, position)
        else:
            LOGGING.warning(f'INVALID POSITION "{position}" FOR OHCT FILTER')

    @ci_main_board_present
    def all_off(self):
        if self.pwm is None:
            LOGGING.info("Skipping all_off: no hardware")
            return
        self.pwm.set_all_pwm(0, 0)


# ---- WRAPPER FIX (IMPORTANT) ----
def set_OHCT_position(position):
    driver = ServoDriver()

    if driver.pwm is None:
        print("SKIP OHCT: hardware not available")
        return

    driver.set_OHCT_to_index(position)