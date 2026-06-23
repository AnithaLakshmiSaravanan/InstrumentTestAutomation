from __future__ import absolute_import
import re
import numpy

from framework.GPIO.servo_driver import set_OHCT_position
from framework.assay_general.Optical_Cal_Values import OpticalCalValues
from framework.assay_general.base_test_general import BaseTestGeneral
from framework.assay_general.constants import PLASMA_FILTER, WHOLE_BLOOD_FILTER
from tests_basic.basic_constants import XMSG_COMMAND_COMPLETE, MEAS_STATE_IDLE

REGEXP_PHOTODIODE_VOLTS = re.compile(r'photodiodeVolts\s+= ([0-9.]+)V')
REGEXP_OHCT_CALCULATIONS = re.compile(r'HCT Value\s+\|\s+= (?P<HCT>-?[0-9.]+) %\n' +
                                      r'ABSORBANCE \| CYAN = (?P<cyan>-?[0-9.]+) \| IR = (?P<IR>-?[0-9.]+)')
SET_OHCT_POSITION = "set_OHCT_position"

READINGS = [
    (SET_OHCT_POSITION, PLASMA_FILTER, 0, 0),
    ("dry_dark", 0, 200, 0),
    ("dry_cyan", 1, 200, 1),
    ("dry_IR",   2, 200, 2),
    (SET_OHCT_POSITION, WHOLE_BLOOD_FILTER, 0, 0),
    ("wet_dark", 0, 200, 3),
    ("wet_cyan", 1, 200, 4),
    ("wet_IR",   2, 200, 5),
]

class TestApiOhctcalc(BaseTestGeneral):

    def ohct(self, pos, excitation_time, array_index):
        """
        Run OHCT and get results
        @param pos: int: position / LED to use
        @param excitation_time: int: excitation time
        @param array_index: int: array index to store the result in
        @return float: Photodiode voltage
        """
        self.wait_for_serial_output(XMSG_COMMAND_COMPLETE,
                                    test_step=True,
                                    wrapped_command = "INS OHCTMOV {}".format(pos))
        cmd = "INS OHCT {} {} {}".format(pos, excitation_time, array_index)
        log = self.wait_for_serial_output(XMSG_COMMAND_COMPLETE,
                                          test_step=True,
                                          wrapped_command = cmd)
        match = re.search(REGEXP_PHOTODIODE_VOLTS, log)
        assert match, "Did not get photodiode reading from OHCT pos {}".format(pos)
        return float(match.group(1))

    def ohctcalc(self):
        """
        Instrument calculates OHCT value
        @return dict str->float: cyan, IR and HCT values from OHCTCALC output
        """
        log = self.wait_for_serial_output(MEAS_STATE_IDLE,
                                          test_step=True,
                                          wrapped_command = "INS OHCTCALC")
        match = re.search(REGEXP_OHCT_CALCULATIONS, log)
        assert match, "Did not get OHCT calculation reading from OHCTCALC"
        return {k: float(v) for k, v in match.groupdict().items()}


    def test_api_ohctcalc(self):
        self.log_start("Confirm OHCTCALC algorithm")

        optical_calibration_values = OpticalCalValues()
        optical_calibration_values.read_opt_cal_values()

        # Cover V5P2-SSYSREQ-15474 by checking red min/max
        assert optical_calibration_values.device_hct_red_cal_min, \
            "No hctRedCalibrationMinValue in optical calibration"
        assert optical_calibration_values.device_hct_red_cal_max, \
            "No hctRedCalibrationMaxValue in optical calibration"
        # Cover V5P2-SSYSREQ-15473 for IR
        assert optical_calibration_values.device_hct_ir_cal_min, \
            "No hctIRCalibrationMinValue in optical calibration"
        assert optical_calibration_values.device_hct_ir_cal_max, \
            "No hctIRCalibrationMaxValue in optical calibration"
        # Cover V5P2-SSYSREQ-15472 for Cyan
        assert optical_calibration_values.device_hct_cyan_cal_min, \
            "No hctCyanCalibrationMinValue in optical calibration"
        assert optical_calibration_values.device_hct_cyan_cal_max, \
            "No hctCyanCalibrationMaxValue in optical calibration"

        reading = {}
        for name, pos, excitation_time, array_index in READINGS:
            self.logging.info("Get OHCT reading for {}".format(name))
            if name == SET_OHCT_POSITION:
                self.move_spectrometer_head()
                set_OHCT_position(pos)
            else:
                reading[name] = self.ohct(pos, excitation_time, array_index)

        self.logging.info("Readings: {}".format(reading))
        actual_calculations = self.ohctcalc()

        # Expected calculation based on V5P2-SSYSREQ-15074
        expected_calculations = {"cyan": -numpy.log10(reading['wet_cyan'] / reading['dry_cyan']),
                                 "IR":   -numpy.log10(reading['wet_IR'] / reading['dry_IR'])}
        expected_calculations["HCT"] = (((expected_calculations["cyan"] - expected_calculations["IR"])
                                         - optical_calibration_values.device_hct_intercept)
                                        / optical_calibration_values.device_hct_slope)

        # Check within 1% (0.01)
        self.logging.info("Expected: {}\n  Actual: {}".format(expected_calculations, actual_calculations))
        for idx in expected_calculations.keys():
            assert numpy.isclose(actual_calculations[idx], expected_calculations[idx], rtol=0.01), \
                "Actual did not match expected calculation: {}".format(idx)

        self.log_complete()
