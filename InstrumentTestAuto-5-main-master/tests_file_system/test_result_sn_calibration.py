from framework.assay_general.TR_List import TestResultList
from framework.assay_general.base_test_general import BaseTestGeneral
from framework.test.base_constants import ASSERTION_ERROR, TEST_STEP

DEFAULT_STRIP_NUMBER = "100001"
class TestResultSNCalibration(BaseTestGeneral):
    """
    Class to test the values of Serial Number, Calibration Result and Calibration Status stored in a test result
    are the expected values (Instrument's serial number from EEPROM, the bias from the last spectrometer self test and
    the state of the bias (0-good if spectro self test passes).  This test case is separate from test_result.py
    (V5P2-SSYSVRF-16558) because the Serial Number and Calibration Result in each test result are currently wrong, so
    requirements fail.
    """
    actual_result = None
    expected_sn = None
    expected_bias = None
    expected_calibration_status = None

    def teardown(self):
        pass  # Not required

    def setup(self):
        pass  # Not required

    def test_0_setup(self):
        self.logging.info("*** Setup Start: Get S/N, bias & run a patient test to generate the result to be tested.")

        TestResultSNCalibration.expected_sn = self.get_serial_number()
        TestResultSNCalibration.expected_bias = self.get_current_bias()
        if 0.9 <= TestResultSNCalibration.expected_bias <= 1.1:
            TestResultSNCalibration.expected_calibration_status = 0  # If self test passes, it will be good
        else:
            return False  # If bias is outwith tolerance, patient test cannot run so abandon test.

        self.logging.info(TEST_STEP + "Run patient test")
        self.do_login_admin()
        test_run_log = self.run_dry_patient_test(
            strip_lot=("1000005", DEFAULT_STRIP_NUMBER),
            lot_file="dry_lcf_lct/V13-DRY-HbA1c-inRange-UoM_1000005.lct",
            test_type="HbA1c",
            sample_type="Capillary",
            script_timeout=150,
            clear_timestamps=False)
        assert test_run_log, ASSERTION_ERROR + "Patient test did not generate a result"

        TestResultSNCalibration.actual_result = TestResultList().get_last_result()

        self.logging.info("*** Setup Complete: Get S/N, bias & run a patient test to generate the result to be tested.")

    def test_calibration_result(self):
        self.log_start("POCBUG-2299 causes fail. Test result contains calibration result & status",
                       "Release-CI")  # Need the bias, not calculated on Debug builds

        self.logging.info(TEST_STEP + "Verify test result has expected calibration result")
        assert (TestResultSNCalibration.actual_result.instrument_calibration_result ==
                TestResultSNCalibration.expected_bias), ("{}POCBUG-2299 Expected Bias {}, got {}".format(
                    ASSERTION_ERROR,
                    TestResultSNCalibration.expected_bias,
                    TestResultSNCalibration.actual_result.instrument_calibration_result))

        self.logging.info(TEST_STEP + "Verify test result has expected calibration status")
        assert (TestResultSNCalibration.actual_result.instrument_calibration_status ==
                TestResultSNCalibration.expected_calibration_status), (
            "{}POCBUG-2299 Expected calibration status {}, got {}".format(
                ASSERTION_ERROR,
                TestResultSNCalibration.expected_calibration_status,
                TestResultSNCalibration.actual_result.instrument_calibration_status))
        self.log_complete()

    def test_serial_number(self):
        self.log_start("POCBUG-1132 causes fail. Test result contains serial number")
        assert TestResultSNCalibration.actual_result.instrument_serial_number == TestResultSNCalibration.expected_sn, (
            "{}POCBUG-1132 Expected serial number {}, got {}".format(
                ASSERTION_ERROR,
                TestResultSNCalibration.expected_sn,
                TestResultSNCalibration.actual_result.instrument_serial_number))
        self.log_complete()
