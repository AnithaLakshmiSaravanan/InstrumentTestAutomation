from __future__ import absolute_import
from framework.assay_general.Optical_Cal_Values import OpticalCalValues
from framework.test.test import BaseTestCase



class TestApiOpticalCalValuesPrint(BaseTestCase):

    def test_optical_cal_values_print(self):
        """Testing OPTICAL_CAL_VALUES_PRINT returns all entries in the MCU EEPROM calibration table.
        Covers V5P2-SSYSVRF-6479 and more"""

        self.logging.info("*** Test Start: Optical cal values print command")
        # Batch ID, Manufactured date and Manufactured location are not checked as they are always blank
        EXPECTED_CAL_VALUES = ["device_serial_number",
                               "device_eeprom_version",
                               "device_hw_version",
                               "device_platform_version",
                               "device_htr_cal_slope",
                               "device_htr_intercept_cal",
                               "device_hct_cyan_start",
                               "device_hct_cyan_stop",
                               "device_hct_cyan_cal_min",
                               "device_hct_cyan_cal_max",
                               "device_hct_ir_start",
                               "device_hct_ir_stop",
                               "device_hct_ir_cal_min",
                               "device_hct_ir_cal_max",
                               "device_hct_red_start",
                               "device_hct_red_stop",
                               "device_hct_red_cal_min",
                               "device_hct_red_cal_max",
                               "device_plaque_cal",
                               "device_hct_slope",
                               "device_hct_intercept",
                               "device_sd_formatted"]

        optical_calibration_values = OpticalCalValues()
        optical_calibration_values.read_opt_cal_values()

        assert optical_calibration_values.device_plaque_start, \
            "**** Assertion Error: Plaque start value is not present: {!s}".format(
                optical_calibration_values.device_plaque_start)

        assert optical_calibration_values.device_plaque_stop, \
            "**** Assertion Error: Plaque stop value is not present: {!s}".format(
                optical_calibration_values.device_plaque_stop)

        assert optical_calibration_values.device_spectro_st_result in range(0, 3), \
            "**** Assertion Error: Spectro self test result value is unexpected: {!s}".format(
                optical_calibration_values.device_spectro_st_result)

        # From 2.10 OHCT value now has encoding of LED results, stability and checksum.
        # First two bits can be any value, and checksum is calculated, so just check that all other bits are zero
        assert (optical_calibration_values.device_ohct_st_result & 0xFFFC) == 0, \
            "**** Assertion Error: OHCT self test result value is unexpected: {!s}".format(
                optical_calibration_values.device_ohct_st_result)

        for val in EXPECTED_CAL_VALUES:
            self.logging.info("Checking {} with value {}".format(val, getattr(optical_calibration_values, val)))
            assert getattr(optical_calibration_values, val), \
                "*** Assertion Error: {!s} has no value".format(val)

        self.logging.info("*** Test Complete: Optical cal values print command")
