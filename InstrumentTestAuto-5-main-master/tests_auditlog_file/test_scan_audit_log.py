from __future__ import absolute_import
import re

from framework.application.application import load_pix_data, get_scan_data
from framework.assay_general.TR_List import TestResultList
from framework.assay_general.base_test_general import BaseTestGeneral
from framework.assay_general.constants import SPECTRO_COMMAND_COMPLETE
from framework.immuno.immuno_constants import CHANNEL_0, CHANNEL_1, CHANNEL_2, CHANNEL_3, SPECTRO_DRY_SCAN, \
    SPECTRO_WET_SCAN, SPATIAL_SCAN
from framework.test.base_constants import TEST_START, TEST_STEP, ASSERTION_ERROR, TEST_COMPLETE



class TestScanAuditLog(BaseTestGeneral):
    """
    Test the following requirements:
    * The normalised uncalibrated output of the ADC reading shall be recorded for each assay scan.
      (this is currently the pixelData as output by the SPDG command)
    * The wavelengths (as defined in the assay script), shall be recorded for each assay scan that uses the spectrometer
      as the measurement sensor.
      (seen in the payload of XMSG_SPECTRO_WAVELENGTHS_PRINT)
    Duration:
    """
    # Time it takes to run the LCF DRY_CRP_v12_PTInRange155_QCL1L2Pass_LongRun
    TEST_DURATION = 120

    # Return everything between the SPDG command and the command complete line
    SPDG_PATTERN_LSC = r"(?<= : SPDG 5 {} {};)(.*?)SOURCE:Meas Thread Printer"
    SPDG_PATTERN_MANUAL = r"(?<=SPDG 5 {} {})(.*?)SOURCE:Meas Thread Printer"

    CHANNELS_SCANNED = [CHANNEL_0, CHANNEL_1, CHANNEL_2, CHANNEL_3]

    def _wavelengths_non_zero(self, log):
        """
        Check that wavelengths exist in the response to SPDG log and that none of those are 0
        @param log: str: log containing SPDG response
        @return: bool: False if wavelengths are not found or 1 or more are 0
        """
        WAVELENGTHS_PATTERN = r"(?<=wavelengths: )(.*), }}"
        wavelengths = self.get_list_from_log(WAVELENGTHS_PATTERN, log)
        if wavelengths:
            return all(wavelength != 0 for wavelength in wavelengths)
        return bool(wavelengths)

    def _adc_values_non_zero(self, log):
        """
        Check that pixelData (ADC values) exist in the response to SPDG log, and that not all of those are 0
        @param log: str: log containing SPDG response
        @return: bool: False if pixelData are all 0 or not found
        """
        ADC_VALUES_PATTERN = r"(?<=pixelData: )(.*?\])"
        self.logging.info("Check ADC non zero with log {} END LOG".format(log))
        adc_values = self.get_list_from_log(ADC_VALUES_PATTERN, log)
        if adc_values:
            return not all(adc == 0 for adc in adc_values)
        return bool(adc_values)

    @staticmethod
    def _clean_spdg(log):
        """
        We are only interested in SPDG log lines that start with EVENT: so remove all other lines
        @param log: str: Log containing SPDG output
        @return: str: Log with only lines starting EVENT:
        """
        log_lines = log.split("\n")
        cleaned_log = ""
        for line in log_lines:
            if line.startswith(">>> "):
                line = line[4:]
            if line.startswith("EVENT:"):
                cleaned_log += line + '\r\n'
        return cleaned_log

    def run_spdg_return_clean_response(self, channel, scan_type=SPECTRO_DRY_SCAN):
        serial_out = self.wait_for_serial_output(
            wrapped_command=get_scan_data(SPATIAL_SCAN, channel, scan_type),
            wait_for_value=SPECTRO_COMMAND_COMPLETE)

        compiled_pattern = re.compile(self.SPDG_PATTERN_MANUAL.format(channel, scan_type), re.DOTALL)
        spdg = compiled_pattern.search(serial_out).group(1)
        return self._clean_spdg(spdg)

    def extract_and_check_spdg_response(self, log, channel, scan_type=SPECTRO_DRY_SCAN):
        """
        Find the response to an SPDG command for given channel and scan type in the log provided. Clean the response &
        verify there are ADC values (pixelData) and wavelengths present that are non 0.
        @param log: str: Log of an Instrument test where SPDG command was called in the Lot file script.
        @param channel: int: Channel to identify the SPDG command to get the response for.
        @param scan_type: int: SPECTRO_DRY_SCAN or SPECTRO_WET_SCAN, to identify the SPDG command.
        @return: str: cleaned response to SPDG command.
        """
        compiled_pattern = re.compile(self.SPDG_PATTERN_LSC.format(channel, scan_type), re.DOTALL)
        spdg_response = compiled_pattern.search(log).group(1)
        cleaned_spdg_response = self._clean_spdg(spdg_response)

        assert self._adc_values_non_zero(cleaned_spdg_response), (
                ASSERTION_ERROR + "ADC values are 0 in response to SPDG 5 {} {}".format(channel, scan_type))
        assert self._wavelengths_non_zero(cleaned_spdg_response), (
                ASSERTION_ERROR + "wavelengths not found or 0 in response to SPDG 5 {} {}".format(channel, scan_type))

        return cleaned_spdg_response

    def test_scan_audit_log(self):
        self.logging.info(TEST_START + "Scans audit log contains ADC readings and wavelengths for each scan")

        self.logging.info(TEST_STEP + "Run a QC test")
        self.do_login_user()
        qc_test_log = self.run_dry_qc_test("1000000000000162",
                                           lot_file="dry_lcf_lct/DRY_CRP_v12_PTInRange155_QCL1L2Pass_LongRun.lct",
                                           strip_lot=("5000769", ""), script_timeout=self.TEST_DURATION,
                                           clear_timestamps=True)

        spdg_script_outputs = []
        spdg_file_outputs = []
        for channel in self.CHANNELS_SCANNED:
            self.logging.info(TEST_STEP + "Extracting & checking SPDG response data for channel {}".format(channel))
            spdg_script_outputs.append(self.extract_and_check_spdg_response(qc_test_log, channel, SPECTRO_DRY_SCAN))
            spdg_script_outputs.append(self.extract_and_check_spdg_response(qc_test_log, channel, SPECTRO_WET_SCAN))

        self.logging.info(TEST_STEP + "Load pix file")
        sequence_number = TestResultList().get_last_result_number()
        self.wait_for_serial_output(wrapped_command=load_pix_data(sequence_number),
                                    wait_for_value="{SOURCE:INS,ID:11,NAME:XMSG_COMMAND_COMPLETE")

        for channel in self.CHANNELS_SCANNED:
            self.logging.info(TEST_STEP + "Getting data from pix file for channel {}".format(channel))
            spdg_file_outputs.append(self.run_spdg_return_clean_response(channel, scan_type=SPECTRO_DRY_SCAN))
            spdg_file_outputs.append(self.run_spdg_return_clean_response(channel, scan_type=SPECTRO_WET_SCAN))


        self.logging.info(TEST_STEP + "Verify spdg data matches for file and script")
        for i in range(0, len(self.CHANNELS_SCANNED) * 2):
            assert spdg_file_outputs[i] == spdg_script_outputs[i], (
                    ASSERTION_ERROR + "Iteration {}\nExpected output {}, got {}".format(i, spdg_script_outputs[i],
                                                                                        spdg_file_outputs[i]))

        self.logging.info(TEST_COMPLETE + "Scans audit log contains ADC readings and wavelengths for each scan")
