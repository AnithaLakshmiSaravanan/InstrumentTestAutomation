"""
Testing Immuno Assay - focusing on QOS command calculations.

Created on 4th of June 2019

@author: TP

Check QOS calculations

Ref: 8256 0596 Embedded Application APIs

"""

from __future__ import absolute_import
from parameterized import parameterized

from framework.GPIO.gpio_constants import LED_LOOKUP
from framework.immuno.base_test_immuno import BaseTestImmuno
from framework.immuno.immuno_calculations import TestQOSCalculations

from framework.immuno.immuno_constants import (CHANNEL_0, OPERATION_AVG_WITH_PEAK, OPERATION_AVG_WITH_SUBTRACTION,
                                               OPERATION_AVG_WITH_DIVISION, OPERATION_SUM_WITH_SUBTRACTION)


WAVELENGTH_MIN = 520
WAVELENGTH_MAX = 540
        
START_OF_BAND = 520
END_OF_BAND = 540

STEP_SIZE = 10
NUM_OF_SPECTRA_PER_POS = 3

INT_TIME_0 = 50
INT_TIME_1 = 25
INT_TIME_2 = 5

OPERATION_MAP = {
    OPERATION_AVG_WITH_PEAK:  "OPERATION_AVG_WITH_PEAK",
    OPERATION_AVG_WITH_SUBTRACTION: "OPERATION_AVG_WITH_SUBTRACTION",
    OPERATION_AVG_WITH_DIVISION: "OPERATION_AVG_WITH_DIVISION",
    OPERATION_SUM_WITH_SUBTRACTION: "OPERATION_SUM_WITH_SUBTRACTION"
}

"""
    operation, left_edge, right_edge, start_pos, stop_pos, truncate_low, truncate_high, dry_scan_not_used
    Truncation scenarios moved to test_QOS_truncation_calculations.py
"""

OPERATIONAL_PARAMETERS = [
    (OPERATION_AVG_WITH_PEAK,        3400, 4100, 3400, 4100, None, None, 0),
    (OPERATION_AVG_WITH_PEAK,        3400, 4100, 3500, 4000, None, None, 0),
    (OPERATION_AVG_WITH_SUBTRACTION, 3400, 4100, 3400, 4100, None, None, 0),
    (OPERATION_AVG_WITH_SUBTRACTION, 3400, 4100, 3400, 4000, None, None, 0),
    (OPERATION_AVG_WITH_DIVISION,    3400, 4100, 3400, 4100, None, None, 0),
    (OPERATION_AVG_WITH_DIVISION,    3400, 4100, 3500, 4100, None, None, 0),

    (OPERATION_AVG_WITH_PEAK,        3000, 3500, 3200, 3300, None, None, 1),
    (OPERATION_AVG_WITH_SUBTRACTION, 3000, 3500, 3200, 3300, None, None, 1),

    (OPERATION_SUM_WITH_SUBTRACTION, 3000, 3500, 3000, 3500, None, None, 0),
    (OPERATION_SUM_WITH_SUBTRACTION, 3000, 3500, 3000, 3500, None, None, 1),
    (OPERATION_SUM_WITH_SUBTRACTION, 3000, 3500, 3100, 3400, None, None, 0),
    (OPERATION_SUM_WITH_SUBTRACTION, 3000, 3500, 3100, 3400, None, None, 1),

]


class TestQOSCalc(BaseTestImmuno):
    
    QOSCalc = TestQOSCalculations()

    @classmethod
    def setup_class(cls):
        super(TestQOSCalc, cls).setup_class()

    @classmethod
    def teardown_class(cls, format_sd=True):
        super(TestQOSCalc, cls).teardown_class(format_sd=False)
    
    def run_QOS_command_sequence(self,
                                 operation,
                                 left_edge, right_edge,
                                 start_pos, stop_pos,
                                 truncate_low=None, truncate_high=None,
                                 dry_scan_not_used=0):
        """ 
            The QOS command is highly dependent on other commands that need to run before it, so in order to test it
            a sequence of API commands are sent to the instrument
        """

        INDEX_NR_0 = 0
        INDEX_NR_1 = 1
        INDEX_NR_2 = 2
        
        DELAY_TIME = 2
        EXCITATION_MODE = 2
        
        EXCITATION_TIME_0 = 52
        EXCITATION_TIME_1 = 12
        EXCITATION_TIME_2 = 4
        
        DRY_SCAN = 0
        WET_SCAN = 1
        
        WAVEBAND_INDEX = 0
        
        self.turn_off_led(LED_LOOKUP["LED_0"])
        
        self.optical_channel_define(CHANNEL_0, left_edge, right_edge)
        
        self.spectrometer_scan_measurement_parameters(
            INDEX_NR_0, INT_TIME_0, DELAY_TIME, EXCITATION_TIME_0, EXCITATION_MODE, WAVELENGTH_MIN, WAVELENGTH_MAX)
        
        self.spectrometer_scan_measurement_parameters(
            INDEX_NR_1, INT_TIME_1, DELAY_TIME, EXCITATION_TIME_1, EXCITATION_MODE, WAVELENGTH_MIN, WAVELENGTH_MAX)

        self.spectrometer_scan_measurement_parameters(
            INDEX_NR_2, INT_TIME_2, DELAY_TIME, EXCITATION_TIME_2, EXCITATION_MODE, WAVELENGTH_MIN, WAVELENGTH_MAX)
        
        self.scan_spectrometer_channel(CHANNEL_0, DRY_SCAN, STEP_SIZE, NUM_OF_SPECTRA_PER_POS)
        
        self.turn_on_led(LED_LOOKUP["LED_0"])
        
        self.delay()
        
        self.scan_spectrometer_channel(CHANNEL_0, WET_SCAN, STEP_SIZE, NUM_OF_SPECTRA_PER_POS)
        
        output = self.quantify_optical_signal(
            CHANNEL_0,
            WAVEBAND_INDEX,
            START_OF_BAND,
            END_OF_BAND,
            operation,
            self.qos_start_pos_correction(start_pos, left_edge),
            self.qos_stop_pos_correction(stop_pos, right_edge),
            offset=0,
            dry_scan_not_used=dry_scan_not_used,
            truncate_low=truncate_low,
            truncate_high=truncate_high
        )

        return output

    @staticmethod
    def create_name_string(operation, left_edge, right_edge, start_pos, stop_pos, truncate_low, truncate_high,
                           dry_scan_not_used):

        if left_edge == start_pos and right_edge == stop_pos:
            width = "Full width"
        else:
            width = "Narrowed"

        if truncate_high or truncate_low:
            truncation = "with truncation"
        else:
            truncation = ""

        if dry_scan_not_used:
            dry_mode = "ignoring Dry Scan"
        else:
            dry_mode = "subtracting Dry Scan"

        return 'Verifying QOS averaging calculations - operation {}, {}, {}, {}.'.format(
            OPERATION_MAP.get(operation, operation), width, truncation, dry_mode)


    @parameterized.expand(OPERATIONAL_PARAMETERS)
    def test_qos_command_calculations(self, operation, left_edge, right_edge, start_pos, stop_pos,
                                      truncate_low, truncate_high, dry_scan_not_used):
        """ Verifying QOS averaging calculations - generic.

            The QOS command is intended to quantify the optical signal of a spectrum, it produces a value
            for the waveband of interest.
            The command uses the background and fluorescent spectrometer data
            of the specified channel.

            This test is testing the QOS command calculations, operation as per argument.

            At the end, the QOS averaging calculations are verified by taking the dry and wet
            spectrometer data from the buffer and performing averaging and normalisation.

        """
        self.disable_led_check()

        self.logging.info("*** Test Start: {}".format(self.create_name_string(operation, left_edge, right_edge,
                                                                              start_pos, stop_pos,
                                                                              truncate_low, truncate_high,
                                                                              dry_scan_not_used)))

        window_size = self.get_pixel_window_size(WAVELENGTH_MIN, WAVELENGTH_MAX)

        output = self.run_QOS_command_sequence(operation, left_edge, right_edge, start_pos, stop_pos,
                                               truncate_low, truncate_high, dry_scan_not_used)

        dry_uut, wet_uut, int_time, _offset, QOS_value_uut = self.return_qos_calculations_params(output)

        spdg_data_dry_for_QOS, spdg_data_wet_for_QOS = self.QOSCalc.get_spectro_data_for_QOS_calculations(
            start_pos, stop_pos, left_edge, right_edge, STEP_SIZE, CHANNEL_0, NUM_OF_SPECTRA_PER_POS,
            window_size, WAVELENGTH_MIN, WAVELENGTH_MAX, START_OF_BAND, END_OF_BAND)

        result = self.QOSCalc.verify_QOS_calculations(
            spdg_data_dry_for_QOS, spdg_data_wet_for_QOS, NUM_OF_SPECTRA_PER_POS, operation,
            wet_uut, dry_uut, int_time, INT_TIME_0, INT_TIME_1, INT_TIME_2, QOS_value_uut, dry_scan_not_used,
            truncate_low, truncate_high)

        assert result, 'ERROR: QOS Optical Signal calculations do not match.'

        self.logging.info("*** Test Complete: {}".format(self.create_name_string(operation, left_edge, right_edge,
                                                                              start_pos, stop_pos,
                                                                              truncate_low, truncate_high,
                                                                              dry_scan_not_used)))
