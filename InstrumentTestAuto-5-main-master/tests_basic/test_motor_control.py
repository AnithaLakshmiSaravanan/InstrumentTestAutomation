'''
Created on 21 Sep 2017

@author: jgf

'''

from __future__ import absolute_import
from framework.test.test import BaseTestCase



PD_RED_POS = 1615  # Calibrated LED/PD position, Red (steps)
PD_CYAN_POS = 1205  # Calibrated LED/PD position, Cyan (steps)
PD_IR_POS = 2175  # Calibrated LED/PD position, IR (steps)
PD_DARK_POS = 100  # Calibrated LED/PD position, Dark (steps)
PD_LED_RED = 3  # Enum for RED LED
PD_LED_IR = 2  # Enum for IR LED
PD_LED_DARK = 0  # Enum for DARK LED
PD_LED_CYAN = 1  # Enum for CYAN LED
PD_LED_WARM = 200  # Default LED warm-up/excitation time (msecs)


TOLERANCE = 0.1
ITERATIONS = 10
MAX_POSITION = 2800


def init_read_sanity_check(initial_read):
    '''Valicate the intial reading is a valid LED reading'''
    if initial_read is None:
        BaseTestCase.logging.error("initial read is None")
        return False
    elif initial_read < 0.5:
        BaseTestCase.logging.error("initial read is low")
        return False
    else:
        return True


def check_led_reading(reading, initReading):
    '''Validate the reading is within tolerence from initial read'''
    try:
        if ((float(reading) > (float(initReading) + TOLERANCE)) or
                (float(reading) < (float(initReading) - TOLERANCE))):
            BaseTestCase.logging.error(
                'Position reading outside of tolerances.')
            return False
    except (TypeError, ValueError) as err:
        msg = 'Reading invalid! {}'.format(err)
        BaseTestCase.logging.error(msg)
        return False
    return True


class TestMotorControl(BaseTestCase):

    @classmethod
    def teardown_class(cls):
        super(TestMotorControl, cls).teardown_class(format_sd=False)

# redundant tests commented out
#     def testMotorControl_001_cyc100_ledCy_defExc_tol0p010(self):
#         self.move_spectrometer_head(PD_CYAN_POS)
#         initial_read = self.measure_photodiode(
#             PD_LED_CYAN, PD_LED_WARM, PD_CYAN_POS)
#
#         assert init_read_sanity_check(initial_read), 'init read failed'
#
#         for _ in range(ITERATIONS):
#             self.move_spectrometer_head(PD_CYAN_POS)
#             reading = self.measure_photodiode(
#                 PD_LED_CYAN, PD_LED_WARM, PD_CYAN_POS)
#             assert check_led_reading(
#                 reading, initial_read), 'The reading is out of tolerence'

# redundant tests commented out
#     def testMotorControl_002_cyc100_ledIr_defExc_tol0p010(self):
#         self.move_spectrometer_head(PD_LED_IR)
#         initial_read = self.measure_photodiode(
#             PD_LED_IR, PD_LED_WARM, PD_IR_POS)
#
#         assert init_read_sanity_check(initial_read), 'init read failed'
#
#         for _ in range(ITERATIONS):
#             self.move_spectrometer_head(PD_IR_POS)
#             reading = self.measure_photodiode(
#                 PD_LED_IR, PD_LED_WARM, PD_IR_POS)
#             assert check_led_reading(
#                 reading, initial_read), 'The reading is out of tolerence'

# redundant tests commented out
#     def testMotorControl_003_cyc100_ledRd_defExc_tol0p010(self):
#         self.move_spectrometer_head(PD_RED_POS)
#         initial_read = self.measure_photodiode(
#             PD_LED_RED, PD_LED_WARM, PD_RED_POS)
#
#         assert init_read_sanity_check(initial_read), 'init read failed'
#
#         for _ in range(ITERATIONS):
#             self.move_spectrometer_head(PD_RED_POS)
#             reading = self.measure_photodiode(
#                 PD_LED_RED, PD_LED_WARM, PD_RED_POS)
#             assert check_led_reading(
#                 reading, initial_read), 'The reading is out of tolerence'

    def testMotorControl_004_cyc100_MaxMove_tol0p010(self):
        self.logging.info('*** Test Start: Basic Motor Control Sanity Test')
        for _ in range(ITERATIONS):
            try:
                self.move_spectrometer_head(MAX_POSITION)
            except:
                raise

            self.move_spectrometer_head()


# redundant tests commented out
#     def testMotorControl_005_cyc100_ledIr_defExc_SmallSteps_tol0p010(self):
#         self.move_spectrometer_head(PD_IR_POS)
#         initial_read = self.measure_photodiode(
#             PD_LED_IR, PD_LED_WARM, PD_IR_POS)
#
#         assert init_read_sanity_check(initial_read), 'init read failed'
#
#         for i in range(MAX_POSITION / 10):
#             self.move_spectrometer_head((i * 100))
#             if (i * 100) >= (PD_IR_POS - 200):
#                 self.move_spectrometer_head(PD_IR_POS)
#                 reading = self.measure_photodiode(
#                     PD_LED_IR, PD_LED_WARM, PD_IR_POS)
#                 break
#
#         assert check_led_reading(
#             reading, initial_read), 'The reading is out of tolerence'
