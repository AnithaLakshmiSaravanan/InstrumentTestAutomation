"""
Automated test for Manual V5P2-SSYSVRF-6449
Verify that the spectrometer self-test shall pass if the mean difference is between
"plaqueCalibrationValue * (1 - spectrometerSelfTestToleranceValue)" and
"plaqueCalibrationValue * (1 + spectrometerSelfTestToleranceValue)".

"""

from __future__ import absolute_import

import re

from framework.application.application import (spectro_self_tst_get_start_wavelength,
                                               spectro_self_tst_get_end_wavelength,
                                               spectro_self_tst_set_start_wavelength,
                                               spectro_self_tst_set_end_wavelength, spectro_self_tst_set_tolerance,
                                               spectro_self_tst_get_tolerance, spectro_scan_self_tst, get_mean_diff)
from framework.application.constants import SPECTRO_ST_PASSED
from framework.immuno.base_test_immuno import BaseTestImmuno
from framework.test.base_constants import OK_STATUS, SPECTRO_STANDARD_CALIBRATION, ERROR_STATUS

START_WAVELENGTH_PATTERN = r"(?<=:{Start Wavelength = )(\d*)"
END_WAVELENGTH_PATTERN = r"(?<={End Wavelength = )(\d*)"
TOLERANCE_PATTERN = r"(?<=:{Tolerance = )([\d.]+)"

class TestSpectroSelfTestMeanDiff(BaseTestImmuno):

    @classmethod
    def teardown_class(cls, **kwargs):
        cls.logging.info("Restore standard calibration teardown: {}".format(SPECTRO_STANDARD_CALIBRATION))
        cls.set_spectro_calibration(SPECTRO_STANDARD_CALIBRATION)
        assert cls.get_current_spectro_calibration() == SPECTRO_STANDARD_CALIBRATION, \
            "Could not restore standard calibration, rig may behave oddly"
        super(TestSpectroSelfTestMeanDiff, cls).teardown_class()

    def test_spectro_self_test_mean_diff(self):

        self.log_start("Spectrometer self-test shall pass if the mean difference is within 10%", "Release-CI")

        plaque_cal = int(self.get_optical_cal_value("plaqueCalibrationValue"))
        self.logging.info("Plaque cal value: {!s}".format(plaque_cal))

        initial_start_wavelength = re.findall(START_WAVELENGTH_PATTERN,
                                              self.wait_for_serial_output(OK_STATUS,
                                                                          wrapped_command=spectro_self_tst_get_start_wavelength(),
                                                                          error_condition=ERROR_STATUS))
        initial_end_wavelength = re.findall(END_WAVELENGTH_PATTERN,
                                            self.wait_for_serial_output(OK_STATUS,
                                                                        wrapped_command=spectro_self_tst_get_end_wavelength(),
                                                                        error_condition=ERROR_STATUS))

        initial_tolerance = re.findall(TOLERANCE_PATTERN,
                                       self.wait_for_serial_output(OK_STATUS,
                                                                   wrapped_command=spectro_self_tst_get_tolerance(),
                                                                   error_condition=ERROR_STATUS))

        new_start_wavelength = int(initial_start_wavelength[0])+5
        new_end_wavelength = int(initial_end_wavelength[0])+5
        new_tolerance = round(float(initial_tolerance[0]),1)


        self.wait_for_serial_output(OK_STATUS, wrapped_command=spectro_self_tst_set_start_wavelength(
                                                                                start_wavelength=new_start_wavelength))
        self.wait_for_serial_output(OK_STATUS, wrapped_command=spectro_self_tst_set_end_wavelength(
                                                                                end_wavelength=new_end_wavelength))
        self.wait_for_serial_output(OK_STATUS, wrapped_command=spectro_self_tst_set_tolerance(tolerance=new_tolerance))



        updated_start_wavelength = re.findall(START_WAVELENGTH_PATTERN,
                                              self.wait_for_serial_output(OK_STATUS,
                                                                          wrapped_command=spectro_self_tst_get_start_wavelength(),
                                                                          error_condition=ERROR_STATUS))
        updated_end_wavelength = re.findall(END_WAVELENGTH_PATTERN,
                                            self.wait_for_serial_output(OK_STATUS,
                                                                        wrapped_command=spectro_self_tst_get_end_wavelength(),
                                                                        error_condition=ERROR_STATUS))
        updated_tolerance = re.findall(TOLERANCE_PATTERN,
                                       self.wait_for_serial_output(OK_STATUS,
                                                                   wrapped_command=spectro_self_tst_get_tolerance(),
                                                                   error_condition=ERROR_STATUS))


        assert int(updated_start_wavelength[0]) == new_start_wavelength, ("Incorrect Start Wavelength was set. Expected: {} "
                                                                          "Actual: {}".format(new_start_wavelength,
                                                                                        updated_start_wavelength[0]))

        assert int(updated_end_wavelength[0]) == new_end_wavelength, ("Incorrect End Wavelength was set. Expected: {} "
                                                                      "Actual: {}".format(new_end_wavelength,
                                                                                          updated_end_wavelength[0]))

        assert round(float(updated_tolerance[0]),1) == new_tolerance, ("Incorrect Tolerance was set. Expected: {} Actual: {}".
                                                        format(new_tolerance, updated_tolerance[0]))

        self.disable_led_check()

        st_log = self.wait_for_serial_output(SPECTRO_ST_PASSED, timeout=70,
                                             error_condition=ERROR_STATUS,
                                             wrapped_command=spectro_scan_self_tst(
                                                 start_wavelength=new_start_wavelength,
                                                 end_wavelength=new_end_wavelength,
                                                 tolerance=new_tolerance)
                                             )

        assert st_log, "Spectro Self test did not pass"


        mean_diff_log = get_mean_diff(st_log)

        mean_diff_lower_limit = round(plaque_cal * (1-new_tolerance),4)
        mean_diff_upper_limit = round(plaque_cal * (1+new_tolerance),4)

        self.logging.info("MEAN DIFF {}".format(mean_diff_log))


        assert (mean_diff_upper_limit >= round(float(mean_diff_log[0]),4) >= mean_diff_lower_limit), ("Mean diff is not in tolerance,"
            "Upper limit: {}, Actual value: {}, Lower limit: {}".format(mean_diff_upper_limit,
                                                                        round(float(mean_diff_log[0]),4),
                                                                        mean_diff_lower_limit))

        self.restart_uut()

        self.logging.info("RE-SETTING Calibration values")
        self.wait_for_serial_output(OK_STATUS,
                                    wrapped_command=spectro_self_tst_set_start_wavelength(
                                        start_wavelength=int(initial_start_wavelength[0])))
        self.wait_for_serial_output(OK_STATUS,
                                    wrapped_command=spectro_self_tst_set_end_wavelength(
                                        end_wavelength=int(initial_end_wavelength[0])))
        self.wait_for_serial_output(OK_STATUS,
                                    wrapped_command=spectro_self_tst_set_tolerance(
                                        tolerance=round(float(initial_tolerance[0]),1)))

        self.restart_uut()

        self.log_complete()
