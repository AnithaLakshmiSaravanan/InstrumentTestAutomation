from __future__ import absolute_import
from framework.assay_general.constants import SCDLS_STATUS_OK
from framework.immuno.base_test_immuno import BaseTestImmuno
from framework.immuno.immuno_constants import (CHANNEL_0,
                                               ERROR_BAD_ARGS, ERROR, OPERATION_SUM_WITH_SUBTRACTION)

INDEX_NR_0 = 0
INDEX_NR_1 = 1
INDEX_NR_2 = 2

DELAY_TIME = 2
EXCITATION_MODE = 2

DRY_SCAN = 0
WET_SCAN = 1

WAVELENGTH_BAND_INDEX = 0

SPDG_SPATIAL = 5


class TestIDSErrors(BaseTestImmuno):

    @classmethod
    def setup_class(cls):
        pass  # Performed as part of "test setup"

    @classmethod
    def teardown_class(cls):
        pass  # Performed as part of "test teardown"

    def setup(self):
        """ Power cycle the instrument between tests to clear out the buffer.
        """
        super(TestIDSErrors, self).setup_class()
        super(TestIDSErrors, self).setup()

    def teardown(self):
        """ Power cycle the instrument between tests to clear out the buffer.
        """
        super(TestIDSErrors, self).teardown_class()

    def test_ignoredryscan_errors(self):
        """ Test to verify QOS ignoredryscan errors on bad args
            Currently fails due to POCBUG-1648 (missing bad arg checking)
        """

        LEFT_EDGE = 500
        RIGHT_EDGE = 4100

        EXCITATION_TIME_0 = 52000

        WAVELENGTH_MIN = 500
        WAVELENGTH_MAX = 650

        INT_TIME_0 = 50

        STEP_SIZE = 15
        NUM_OF_SPECTRA_PER_POS = 1

        self.disable_led_check()

        self.logging.info(
            '*** Test Start: Testing ignoredryscan errors')

        self.optical_channel_define(CHANNEL_0, LEFT_EDGE, RIGHT_EDGE)

        self.spectrometer_scan_measurement_parameters(
            INDEX_NR_0, INT_TIME_0, 2000, EXCITATION_TIME_0, 2, WAVELENGTH_MIN, WAVELENGTH_MAX)

        # Handles issue with motor still being busy.
        self.sleep(2.)

        self.scan_spectrometer_channel(CHANNEL_0, DRY_SCAN, STEP_SIZE, NUM_OF_SPECTRA_PER_POS)

        self.wait_for_serial_output(SCDLS_STATUS_OK,
                                    wrapped_command="INS SCDLS 0 520 0 0 0.7 200 0 100",
                                    error_condition=ERROR
                                    )

        self.scan_spectrometer_channel(CHANNEL_0, DRY_SCAN, STEP_SIZE, NUM_OF_SPECTRA_PER_POS)

        self.scan_spectrometer_channel(CHANNEL_0, WET_SCAN, STEP_SIZE, NUM_OF_SPECTRA_PER_POS)

        for ids in [2, -1]:
            output = self.quantify_optical_signal_error(
                CHANNEL_0, WAVELENGTH_BAND_INDEX, 550, 600,
                OPERATION_SUM_WITH_SUBTRACTION,
                start_position=0, stop_position=0, offset=0,
                ignore_dry_scan=ids,
                expected_error=ERROR_BAD_ARGS)

            assert output, 'ERROR: Expected BAD_ARGS error on invalid ignoreDryScan value {}'.format(ids)

        self.logging.info(
            '*** Test Complete: Testing ignoredryscan errors')
