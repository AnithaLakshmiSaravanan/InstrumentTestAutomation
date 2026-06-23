'''
V5P2-SSYSREQ-15021 : The software shall report an error and abort the test if any of the checks fail.

The following verification checks are covered in this test:
V5P2-SSYSREQ-15022
        The QOS command shall verify that the data within the spectrum buffers provided used the same
        fluorophore optical sensor measurement parameters.
V5P2-SSYSREQ-15023
        The QOS command ( if using dry scan) shall verify that the same number of spectra are available in both
         the background and fluorescent buffers.
'''

from __future__ import absolute_import
from framework.assay_general.constants import WHOLE_BLOOD_FILTER, FINGER_STICK_BLOOD, \
    ERROR_CODE_SPECTROMETER_INVALID_WAVELENGTH, ERROR_CODE_SCANS_NOT_MATCHING
from framework.immuno.base_test_ddimer import BaseTestDDimer
from framework.immuno.immuno_constants import DDIMER_HEADER_FILE, ERROR_SPECTROMETER_INVALID_WAVELENGTH, \
    SPSC_COMMAND_ACCEPTED, ERROR, QOS_COMMAND, ERROR_SCANS_NOT_MATCHING

QOS_SPECTRUM_BUFFER_PARAM_VERF_FAIL = "ddimer_binaries/DDimer_1000243_wavelength_out_of_range_to_qos_wavelengths.bin"
QOS_MORE_SPECTRA_DRY_SCAN = "ddimer_binaries/DDimer_1000243_dry_scan_with_more_number_of_spectra.bin"
QOS_NO_DRY_SCAN_DATA = "ddimer_binaries/DDimer_1000243_with_out_dry_scan_QOS_to_use_dry_scan.bin"

class TestQOSChecksFailAbortPT(BaseTestDDimer):

    @classmethod
    def setup_class(cls):
        pass  # Performed as part of "test setup"

    @classmethod
    def teardown_class(cls):
        pass  # Performed as part of "test teardown"

    def setup(self):
        '''Always run at the start of each test'''
        super(TestQOSChecksFailAbortPT, self).setup_class(nfc_tag='')
        super(TestQOSChecksFailAbortPT, self).setup()

    def teardown(self):
        '''Always run at the end of each test'''
        super(TestQOSChecksFailAbortPT, self).teardown_class(format_sd=False)

    def run_ddimer_sequence_qos_error(self, expected_error_condition):
        self.wait_for_serial_output(SPSC_COMMAND_ACCEPTED,
                                    timeout=240,
                                    error_condition=ERROR)

        self._turn_on_low_sample_leds()

        self.wait_for_serial_output(QOS_COMMAND,
                                    timeout=60,
                                    error_condition=expected_error_condition)

        self.clear_error_and_complete_to_end()

    def test_qos_spectrum_buffer_params_verf_fail_abort_pt(self):
        '''
        V5P2-SSYSREQ-15022
        The QOS command shall verify that the data within the spectrum buffers provided used the same
        fluorophore optical sensor measurement parameters.

        The software shall report an error (Error: 108-1512 : ERROR_SPECTROMETER_INVALID_WAVELENGTH - Requested
        wavelength is out of range for spectro scan.) and abort the test when the checks fail.

        The start and end wavelength parameters in the QOS command should be within the minimum and maximum wavelength
         parameters of the SSCPARAM command.
        '''
        assert self.overwrite_and_program_new_lot_file(file0=DDIMER_HEADER_FILE,
                                                       file1=QOS_SPECTRUM_BUFFER_PARAM_VERF_FAIL), (
                                                                                    'FAIL: Error programming new tag.')

        self.logging.info(
            '*** Test Start: Abort Test when spectrum buffer params verification fail for QOS')

        self.ddimer_setup_no_patient_details(sample='Capillary', ohct_filter=WHOLE_BLOOD_FILTER)

        self.run_ddimer_sequence_qos_error(ERROR_SPECTROMETER_INVALID_WAVELENGTH)

        result = self._verify_sample_type_and_error_code(error_code_expected=ERROR_CODE_SPECTROMETER_INVALID_WAVELENGTH,
                                                         sample_type_expected=FINGER_STICK_BLOOD)

        assert result, 'ERROR: Failed to verify Sample type and Error Code.'

        self.logging.info(
            '*** Test Complete: Abort Test when spectrum buffer params verification fail for QOS')

    def test_qos_number_of_spectra_verf_fail_abort_pt(self):
        '''
        V5P2-SSYSREQ-15023
        The QOS command ( if using dry scan) shall verify that the same number of spectra are available in both
         the background and fluorescent buffers.

        The software shall report an error (Error: 108-2511 : ERROR_SCANS_NOT_MATCHING - Immunoassay case where
         Dry and Wet scans do not match hence impossible to quantify.) and abort the test when the checks fail.

        The number of spectra captured in the SPSC command for both dry and wet scans used for the QOS should be same.
        '''
        assert self.overwrite_and_program_new_lot_file(file0=DDIMER_HEADER_FILE,
                                                       file1=QOS_MORE_SPECTRA_DRY_SCAN), \
            'FAIL: Error programming new tag.'

        self.logging.info(
            '*** Test Start: Abort Test when number of spectra available verification fail for QOS')

        self.ddimer_setup_no_patient_details(sample='Capillary', ohct_filter=WHOLE_BLOOD_FILTER)

        self.run_ddimer_sequence_qos_error(ERROR_SCANS_NOT_MATCHING)

        result = self._verify_sample_type_and_error_code(error_code_expected=ERROR_CODE_SCANS_NOT_MATCHING,
                                                         sample_type_expected=FINGER_STICK_BLOOD)

        assert result, 'ERROR: Failed to verify Sample type and Error Code.'

        self.logging.info(
            '*** Test Complete: Abort Test when number of spectra available verification fail for QOS')

    def test_qos_no_dry_scan_verf_fail_abort_pt(self):
        '''
        V5P2-SSYSREQ-15023
        The QOS command (if using dry scan) shall verify that the dry scan data is available in the fluorescent buffers.

        The software shall report an error (Error: 108-2511 : ERROR_SCANS_NOT_MATCHING - Immunoassay case where
         Dry and Wet scans do not match hence impossible to quantify.) and abort the test when the checks fail.

        '''
        assert self.overwrite_and_program_new_lot_file(file0=DDIMER_HEADER_FILE,
                                                       file1=QOS_NO_DRY_SCAN_DATA), 'FAIL: Error programming new tag.'

        self.logging.info(
            '*** Test Start: Abort Test when no dry scan data is available for QOS with dry scan enabled')

        self.ddimer_setup_no_patient_details(sample='Capillary', ohct_filter=WHOLE_BLOOD_FILTER)

        self.run_ddimer_sequence_qos_error(ERROR_SCANS_NOT_MATCHING)

        result = self._verify_sample_type_and_error_code(error_code_expected=ERROR_CODE_SCANS_NOT_MATCHING,
                                                         sample_type_expected=FINGER_STICK_BLOOD)

        assert result, 'ERROR: Failed to verify Sample type and Error Code.'

        self.logging.info(
            '*** Test Complete: Abort Test when no dry scan data is available for QOS with dry scan enabled')
