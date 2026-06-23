from __future__ import absolute_import
import re

import numpy
from framework.test.nottest import nottest

from framework.application.application import spectro_scan_self_tst, spectro_self_tst_get_start_wavelength, \
    spectro_self_tst_get_end_wavelength
from framework.immuno.base_test_immuno import BaseTestImmuno
from framework.immuno.immuno_calculations import TestQOSCalculations
from framework.immuno.immuno_constants import ERROR, CHANNEL_0, OK_STATUS
from framework.test.base_constants import SPECTRO_STANDARD_CALIBRATION, ERROR_STATUS
from tests_immuno.test_QOSNP_calculations import DRY_SCAN


class TestSpectroSelfTestAveraging(BaseTestImmuno):
    """ Check the averaging during self test """
    SPECTRO_ST_START_WAVELENGTH = 525
    SPECTRO_ST_END_WAVELENGTH = 545

    # Check we have the correct values in the EEPROM, these can't be edited in MeterAPI
    SPECTRO_ST_START_WAVELENGTH_EEPROM = 525
    SPECTRO_ST_END_WAVELENGTH_EEPROM = 535

    SCAN_POSITIONS = 11
    MEAN_DIFF_DECIMAL_PLACES = 4

    REGEXP_POC_18474 = "LOG: SpectroST: MeanDiff: .*, PlaqueCal: .*, Bias: .*, WarmUpTime:"

    @classmethod
    def teardown_class(cls, **kwargs):
        cls.logging.info("Restore standard calibration teardown: {}".format(SPECTRO_STANDARD_CALIBRATION))
        cls.set_spectro_calibration(SPECTRO_STANDARD_CALIBRATION)
        assert cls.get_current_spectro_calibration() == SPECTRO_STANDARD_CALIBRATION, \
            "Could not restore standard calibration, rig may behave oddly"
        super(TestSpectroSelfTestAveraging, cls).teardown_class()

    def _run_spectro_st(self, start_wavelength, end_wavelength):
        SPECTRO_ST_TIMEOUT = 550

        self.disable_led_check()

        cmd_spectro_self_test = spectro_scan_self_tst(start_wavelength, end_wavelength)
        output = self.wait_for_serial_output("MeanDiff", timeout=SPECTRO_ST_TIMEOUT,
                                             wrapped_command=cmd_spectro_self_test, error_condition=ERROR_STATUS)
        return output

    def _return_mean_diff(self, st_log):
        MEAN_DIFF_PATTERN = r"(SpectroST:.*MeanDiff: )([\d.]+)"

        match = re.search(MEAN_DIFF_PATTERN, st_log)
        mean_diff = str(match.group(2))

        return round(float(mean_diff), self.MEAN_DIFF_DECIMAL_PLACES)

    def _retrieve_spectro_st_wavelengths(self):
        """Retrieve the wavelengths used for the spectro scan self test """
        ACTUAL_START_WAVELENGTH_PATTERN = r"(?<=:{Start Wavelength = )(\d*)"
        ACTUAL_END_WAVELENGTH_PATTERN = r"(?<={End Wavelength = )(\d*)"

        start_command = spectro_self_tst_get_start_wavelength()
        end_command = spectro_self_tst_get_end_wavelength()

        start_response = self.wait_for_serial_output(OK_STATUS, wrapped_command=start_command, error_condition=ERROR)
        end_response = self.wait_for_serial_output(OK_STATUS, wrapped_command=end_command, error_condition=ERROR)

        actual_wavelength_start_matches = re.findall(ACTUAL_START_WAVELENGTH_PATTERN, start_response)
        actual_wavelength_end_matches = re.findall(ACTUAL_END_WAVELENGTH_PATTERN, end_response)

        actual_wavelength_start = actual_wavelength_start_matches[0]
        actual_wavelength_end = actual_wavelength_end_matches[0]

        return int(actual_wavelength_start), int(actual_wavelength_end)

    @nottest
    def _retrieve_data_from_new_self_test(self, st_log):
        """
            Get data from the existing log
            New ST does scan of all positions and wavelengths, so grab all data
            then narrow down and pick the correct subset
        """
        WAVES_REGEXP = r"XMSG_SPECTRO_WAVELENGTHS_PRINT, PAYLOAD:.*wavelengths: \[(.*)\]"
        SCAN_POS_REGEXP = r"LOG: SPECTRO_ST: plaque scan start position: (\d+), end position: (\d+)"
        DATA_REGEXP = r"XMSG_SPECTRO_PRINT, PAYLOAD:.*pixelData: \[(.*)\]"
        INT_TIME_REGEXP = r"XMSG_SPECTRO_PRINT, PAYLOAD:.*integrationTimeUs=(\d+)"
        START_POS_REGEXP = r"beginPosition\s+=\s+(\d+)"
        STEP_REGEXP = r"stepSize\s+=\s+(\d+)"

        SELF_TEST_INTEGRATION_TIME = 50000

        # This section works out the parameters we shall use to narrow the data down
        match = re.search(WAVES_REGEXP, st_log)
        assert match, "Could not find SPECTRO_WAVELENGTHS in self-test"
        wavelengths = [float(x) for x in str(match.group(1)).split(", ")]
        # Algorithm is to start at closest wl to args and end at closest wl to args
        start_index = numpy.argmin(numpy.abs(numpy.array(wavelengths)-self.SPECTRO_ST_START_WAVELENGTH))
        end_index = numpy.argmin(numpy.abs(numpy.array(wavelengths)-self.SPECTRO_ST_END_WAVELENGTH))
        selected_wavelengths = [(i, x) for i, x in enumerate(wavelengths) if
                                start_index <= i <= end_index]
        self.logging.info("Wavelength count: {} Selected wavelengths {}".format(len(wavelengths), selected_wavelengths))
        match = re.search(SCAN_POS_REGEXP, st_log)
        assert match, "Could not find plaque start & stop positions in st_log: \n{}\n *** END LOG ***".format(st_log)
        calc_start_pos = int(match.group(1))
        calc_end_pos = int(match.group(2))
        self.logging.info("Calc Positions start: {} end {}".format(calc_start_pos, calc_end_pos))
        matches = re.findall(INT_TIME_REGEXP, st_log)
        assert match, "Could not find integration times"
        for match in matches:
            assert int(match) == SELF_TEST_INTEGRATION_TIME, "Invalid integration time was used {}".format(match)
        match = re.search(START_POS_REGEXP, st_log)
        assert match, "Could not find scan start position"
        scan_start_pos = int(match.group(1))
        match = re.search(STEP_REGEXP, st_log)
        assert match, "Could not find scan step size"
        scan_step = int(match.group(1))
        self.logging.info("Scan Start: {} step {}".format(scan_start_pos, scan_step))
        # Calculate indexes of interest in array by subtracting start of scan and divide by step
        # Use // for integer division with integer result
        start_index = (calc_start_pos - scan_start_pos) // scan_step
        end_index = (calc_end_pos - scan_start_pos) // scan_step
        self.logging.info("Start index: {} End index {}".format(start_index, end_index))

        # Retrieve all the data put out from self test
        position_data = re.findall(DATA_REGEXP, st_log)
        position_data = [[float(x) for x in str(pos).split(", ")] for pos in position_data]
        # Narrow down data by position
        selected_position_data = position_data[start_index:end_index + 1]
        # Narrow down data by wavelength
        subset = [[pos[i] for i, x in selected_wavelengths] for pos in selected_position_data]

        samples = numpy.array(subset)
        return samples

    def test_spectro_self_test_averaging(self):
        """ Based on Manual Jama test case V5P2-SSYSVRF-6489 (now historical)
        Verify that the software shall calculate the mean of all wavelength averaged values to determine the mean
        difference as part of the spectrometer self-test.

        Up to v1.29.0:
        This test relies on sending the SPDG command while data is still present.  To enable this we run the self test
        with spectrometer warm up taking place, which keeps the data for longer than if warm up was not entered. If
        this test fails, modify the SPECTRO_ST_END_WAVELENGTH at the top of this file to bring the bias between 0.85
        and 0.94 (value is inversely proportional to the bias)

        Once POC-18474 is in build, we expect quite different behaviours: all wavelengths and positions are always
        scanned by self test and then only the analysis narrows down to the area of interest
        """
        calculations = TestQOSCalculations()

        self.logging.info("*** Test Start: Spectrometer Self Test Averaging")

        # Verify V5P2-SSYSREQ-15534
        actual_start_wavelength, actual_end_wavelength = self._retrieve_spectro_st_wavelengths()

        assert actual_start_wavelength == self.SPECTRO_ST_START_WAVELENGTH_EEPROM, \
            "*** Assertion Error: Start wavelength is {!s}, not the expected {!s}".format(
                actual_start_wavelength, self.SPECTRO_ST_START_WAVELENGTH_EEPROM)
        assert actual_end_wavelength == self.SPECTRO_ST_END_WAVELENGTH_EEPROM, \
            "*** Assertion Error: End wavelength is {!s}, not the expected {!s}".format(
                actual_end_wavelength, self.SPECTRO_ST_END_WAVELENGTH_EEPROM)

        st_log = self._run_spectro_st(self.SPECTRO_ST_START_WAVELENGTH, self.SPECTRO_ST_END_WAVELENGTH)
        mean_diff = self._return_mean_diff(st_log)

        # Branch here depending on which Spectro Self Test we have:
        st_new_type = re.search(self.REGEXP_POC_18474, st_log)
        if st_new_type:
            # Match means new style self-test
            samples = self._retrieve_data_from_new_self_test(st_log)

        else:
            # No match, so old-style self-test
            spdg_status, spdg_data = calculations.get_SPDG_QOS(CHANNEL_0, DRY_SCAN)
            self.logging.info("*** SPDG Output: {!s}".format(spdg_data))

            # Cast values in spdg_data 2D array to floats as they are returned as strings
            spdg_data = [[float(y) for y in x] for x in spdg_data]

            # Convert sample data to numpy array to calculate expected mean diff
            samples = numpy.array(spdg_data)

        expected_mean_diff = round(numpy.average(samples), self.MEAN_DIFF_DECIMAL_PLACES)

        assert mean_diff == expected_mean_diff, \
            "*** Assertion error: MeanDiff {!s} does not match expected {!s}".format(mean_diff, expected_mean_diff)

        self.logging.info("*** Test Complete: Spectrometer Self Test Averaging")
