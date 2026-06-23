"""
Testing SPECTRO_CAL_VALUES_PRINT to cover V5P2-SSYSREQ-15505
Replaces manual V5P2-SSYSVRF-7325
Note "non-volatile memory in the optics head module" refers to the Insion EEPROM, not the MCU EEPROM
"""
from __future__ import absolute_import
import re
from framework.assay_general.base_test_general import BaseTestGeneral


class TestApiSpectroCal(BaseTestGeneral):

    def teardown(self):
        pass  # No teardown needed

    def test_spectro_cal_values_print(self):
        """check that the spectrometer calibration values from the insion / optics head EEPROM can be retrieved"""
        EXPECTED_CAL_ITEMS = ['opticalHctRedDigipotLevel', 'numberOfFirstPixel', 'detectorOffsetVoltageInMv',
                              'excitationPowerInUW', 'spectrometerSeriesNum', 'digipotPosition', 'testRigIdString',
                              'opticalHctCyanDigipotLevel', 'timestampStringOfCalibration', 'ms1458OpticsBoardSeriesNum',
                              'opticalHctIrDigipotLevel', 'calibratedPhotodiodeVinMv', 'calibratedLedCurrentInMa',
                              'calibCartridgeStringId', 'ms1458OpticsBoardRevisionNum']

        self.logging.info('*** TEST START: SPECTRO_CAL_VALUES_PRINT')

        # Check coefficients with pre-existing code
        coeffs = self.get_spectro_calibration_val()
        for val in coeffs:
            try:
                float(val)
            except TypeError:
                self.logging.info("*** Assertion Fail: {} isn't a float. Something wrong with coeffs")



        spectro_cal_vals = str(self.get_spectro_calibration_values())

        cal_val_lines = re.split(r", |\n+", spectro_cal_vals)

        # Finds strings with length of 2 (indicates it's a calibration value we're after) & adds them to a dictionary
        # Only adds items with values to the dictionary
        cal_vals = {v[0]: v[1] for v in [line.split("=") for line in cal_val_lines] if len(v) == 2}
        self.logging.info("I see these calibration values: {}".format(str(cal_vals)))

        # Verify calibration items are all present
        for cal_item in EXPECTED_CAL_ITEMS:
            assert cal_item in list(cal_vals.keys()), "*** Assertion Fail: {} was not found".format(cal_item)

        self.logging.info('*** TEST END: SPECTRO_CAL_VALUES_PRINT')
