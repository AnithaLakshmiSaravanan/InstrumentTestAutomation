'''
Testing QOS command - TC-447, TC-448, TC-449, TC-450, TC-457 and TC-458

Created on 28th May 2019

@author: TP

Check API implementation of QOS command.
ERROR CONDTIION.

Ref: 8256 0596 Embedded Application APIs

'''

from __future__ import absolute_import
from framework.immuno.base_test_immuno import BaseTestImmuno
from framework.immuno.immuno_constants import (OPERATION_AVG_WITH_PEAK, OPERATION_AVG_WITH_DIVISION, CHANNEL_0,
                                               ERROR_BAD_ARGS, ERROR_QOS_DIVIDE_ZERO, ERROR_INVALID_INTEGRATION_TIME,
                                               ERROR_QOS_INVALID_START_STOP_RANGE, ERROR_SCANS_NOT_MATCHING,
                                               ERROR_SPECTROMETER_INVALID_WAVELENGTH, SPECTRO_WET_SCAN, SPECTRO_DRY_SCAN)


INDEX_NR_0 = 0
INDEX_NR_1 = 1
INDEX_NR_2 = 2

DELAY_TIME = 2
EXCITATION_MODE = 2

DRY_SCAN = 0
WET_SCAN = 1

WAVELENGTH_BAND_INDEX = 0

SPDG_SPATIAL = 5
    
class TestQOSCmdError(BaseTestImmuno):

    @classmethod
    def setup_class(cls):
        pass # Performed as part of "test setup"


    @classmethod
    def teardown_class(cls):
        pass # Performed as part of "test teardown"


    def setup(self):
        """ Power cycle the instrument between tests to clear out the buffer.
        """
        super(TestQOSCmdError, self).setup_class()
        super(TestQOSCmdError, self).setup()


    def teardown(self):
        """ Power cycle the instrument between tests to clear out the buffer.
        """
        super(TestQOSCmdError, self).teardown_class()


    def test_QOS_command_error_scans_not_matching_wet(self):
        ''' Test to verify QOS command - Error condition - TC-447

            This test is testing error condition for the QOS command, ERROR_SCANS_NOT_MATCHING.
            Wet/Fluoroscence spectrometer scan only performed before executing QOS command.

            The QOS command is highly dependent on other commands that need to run before it, so in order to test it
            the following API commands are sent to the instrument in this order:

                OCCONFIG 0 3700 3850
                SSCPARAM 0 50 2 52 2 540 560
                SPSC 0 0 10 1
                QOS 0 0 540 560 0 3750 3800

        '''

        LEFT_EDGE = 3700
        RIGHT_EDGE = 3850

        EXCITATION_TIME_0 = 52

        WAVELENGTH_MIN = 540
        WAVELENGTH_MAX = 560

        INT_TIME_0 = 50

        STEP_SIZE = 10
        NUM_OF_SPECTRA_PER_POS = 1

        OPERATION = 0
        START_POSITION = 3750
        STOP_POSITION = 3800

        self.disable_led_check()

        self.logging.info(
            '*** Test Start: Testing quantify optical signal command (QOS) - ERROR_SCANS_NOT_MATCHING - WET.')

        self.optical_channel_define(CHANNEL_0, LEFT_EDGE, RIGHT_EDGE)

        self.spectrometer_scan_measurement_parameters(
            INDEX_NR_0, INT_TIME_0, DELAY_TIME, EXCITATION_TIME_0, EXCITATION_MODE, WAVELENGTH_MIN, WAVELENGTH_MAX)

        # Handles issue with motor still being busy.
        self.sleep(2.)

        self.scan_spectrometer_channel(CHANNEL_0, DRY_SCAN, STEP_SIZE, NUM_OF_SPECTRA_PER_POS)

        output = self.quantify_optical_signal_error(
            CHANNEL_0, WAVELENGTH_BAND_INDEX, WAVELENGTH_MIN, WAVELENGTH_MAX,
            OPERATION, ERROR_SCANS_NOT_MATCHING, self.qos_start_pos_correction(START_POSITION, LEFT_EDGE), self.qos_stop_pos_correction(STOP_POSITION, RIGHT_EDGE))

        assert output, 'ERROR: Verifying ERROR_SCANS_NOT_MATCHING - WET failed.'

        self.logging.info(
            '*** Test Complete: Testing quantify optical signal command (QOS) - ERROR_SCANS_NOT_MATCHING - WET.')


    def test_QOS_command_error_scans_not_matching_dark(self):
        ''' Test to verify QOS command - Error condition - TC-448

            This test is testing error condition for the QOS command, ERROR_SCANS_NOT_MATCHING.
            Dry/Blank spectrometer scan only performed before executing QOS command.

            The QOS command is highly dependent on other commands that need to run before it, so in order to test it
            the following API commands are sent to the instrument in this order:

                OCCONFIG 0 3700 3850
                SSCPARAM 0 50 2 52 2 540 560
                SPSC 0 1 10 1
                QOS 0 0 540 560 0 3750 3800

        '''
        self.disable_led_check()

        self.logging.info(
            '*** Test Start: Testing quantify optical signal command (QOS) - ERROR_SCANS_NOT_MATCHING - DARK.')

        LEFT_EDGE = 3700
        RIGHT_EDGE = 3850

        EXCITATION_TIME_0 = 52

        WAVELENGTH_MIN = 540
        WAVELENGTH_MAX = 560

        INT_TIME_0 = 50

        STEP_SIZE = 10
        NUM_OF_SPECTRA_PER_POS = 1

        START_POSITION = 3750
        STOP_POSITION = 3800

        self.logging.info(
            '*** Test Start: Testing quantify optical signal command (QOS) - ERROR_SCANS_NOT_MATCHING - WET.')

        self.optical_channel_define(CHANNEL_0, LEFT_EDGE, RIGHT_EDGE)

        self.spectrometer_scan_measurement_parameters(
            INDEX_NR_0, INT_TIME_0, DELAY_TIME, EXCITATION_TIME_0, EXCITATION_MODE, WAVELENGTH_MIN, WAVELENGTH_MAX)

        # Handles issue with motor still being busy.
        self.sleep(2.)

        self.scan_spectrometer_channel(CHANNEL_0, WET_SCAN, STEP_SIZE, NUM_OF_SPECTRA_PER_POS)

        output = self.quantify_optical_signal_error(
            CHANNEL_0, WAVELENGTH_BAND_INDEX, WAVELENGTH_MIN, WAVELENGTH_MAX,
            OPERATION_AVG_WITH_PEAK, ERROR_SCANS_NOT_MATCHING,
            self.qos_start_pos_correction(START_POSITION, LEFT_EDGE), self.qos_stop_pos_correction(STOP_POSITION, RIGHT_EDGE))

        assert output, 'ERROR: Verifying ERROR_SCANS_NOT_MATCHING - DARK failed.'

        self.logging.info(
            '*** Test Complete: Testing quantify optical signal command (QOS) - ERROR_SCANS_NOT_MATCHING - DARK.')


    def test_QOS_command_error_invalid_int_time(self):
        ''' Test to verify QOS command - Error condition - TC-449

            This test is testing error condition for the QOS command, ERROR_INVALID_INTEGRATION_TIME.
            The software will not accept the QOS command if the SSCPARAM commands are executed with
            wrong order of integration times.

            The integration times in the SSCPARAM command should go from highest to lowest.
            50 -> 40 -> 60 should trigger invalid integration times error.

            The QOS command is highly dependent on other commands that need to run before it, so in order to test it
            the following API commands are sent to the instrument in this order:

                OCCONFIG 0 3600 3750
                SSCPARAM 0 50 2 52 2 520 535
                SSCPARAM 1 40 2 12 2 520 535
                SSCPARAM 2 60 2 4 2 520 535
                SPSC 0 0 10 3
                SPSC 0 1 10 3
                QOS 0 0 520 535 1 3600 3750


        '''

        LEFT_EDGE = 3600
        RIGHT_EDGE = 3750

        EXCITATION_TIME_0 = 52
        EXCITATION_TIME_1 = 12
        EXCITATION_TIME_2 = 4

        WAVELENGTH_MIN = 520
        WAVELENGTH_MAX = 535

        INT_TIME_0 = 50
        INT_TIME_1 = 40
        INT_TIME_2 = 60

        STEP_SIZE = 10
        NUM_OF_SPECTRA_PER_POS = 3

        START_POSITION = 3650
        STOP_POSITION = 3700


        self.disable_led_check()

        self.logging.info(
            '*** Test Start: Testing quantify optical signal command (QOS) - ERROR_INVALID_INTEGRATION_TIME.')

        self.optical_channel_define(CHANNEL_0, LEFT_EDGE, RIGHT_EDGE)

        self.spectrometer_scan_measurement_parameters(
            INDEX_NR_0, INT_TIME_0, DELAY_TIME, EXCITATION_TIME_0, EXCITATION_MODE, WAVELENGTH_MIN, WAVELENGTH_MAX)

        self.spectrometer_scan_measurement_parameters(
            INDEX_NR_1, INT_TIME_1, DELAY_TIME, EXCITATION_TIME_1, EXCITATION_MODE, WAVELENGTH_MIN, WAVELENGTH_MAX)

        self.spectrometer_scan_measurement_parameters(
            INDEX_NR_2, INT_TIME_2, DELAY_TIME, EXCITATION_TIME_2, EXCITATION_MODE, WAVELENGTH_MIN, WAVELENGTH_MAX)

        self.scan_spectrometer_channel(CHANNEL_0, DRY_SCAN, STEP_SIZE, NUM_OF_SPECTRA_PER_POS)

        self.scan_spectrometer_channel(CHANNEL_0, WET_SCAN, STEP_SIZE, NUM_OF_SPECTRA_PER_POS)

        output = self.quantify_optical_signal_error(
            CHANNEL_0, WAVELENGTH_BAND_INDEX, WAVELENGTH_MIN, WAVELENGTH_MAX,
            OPERATION_AVG_WITH_PEAK, ERROR_INVALID_INTEGRATION_TIME,
            self.qos_start_pos_correction(START_POSITION, LEFT_EDGE), self.qos_stop_pos_correction(STOP_POSITION, RIGHT_EDGE))

        assert output, 'ERROR: Verifying ERROR_INVALID_INTEGRATION_TIME failed.'

        self.logging.info(
            '*** Test Complete: Testing quantify optical signal command (QOS) - ERROR_INVALID_INTEGRATION_TIME.')


    def test_QOS_command_error_bad_args(self):
        ''' Test to verify QOS command - Error condition - TC-450

            This test is testing error condition for the QOS command, ERROR_BAD_ARGS.
            The software will not accept the command if the QOS command has incorrect number
            of arguments or invalid value and will return the error: ERROR_BAD_ARGS

            Testing by not parsing in start position as argument but no stop position.

            The QOS command is highly dependent on other commands that need to run before it, so in order to test it
            the following API commands are sent to the instrument in this order:

                OCCONFIG 0 3800 3950
                SSCPARAM 0 50 2 52 2 540 560
                SSCPARAM 1 20 2 12 2 540 560
                SPSC 0 0 10 2
                SPSC 0 1 10 2
                QOS 0 0 540 560 1 3850


        '''

        LEFT_EDGE = 3800
        RIGHT_EDGE = 3950

        EXCITATION_TIME_0 = 52
        EXCITATION_TIME_1 = 12

        WAVELENGTH_MIN = 540
        WAVELENGTH_MAX = 560

        INT_TIME_0 = 50
        INT_TIME_1 = 20

        STEP_SIZE = 10
        NUM_OF_SPECTRA_PER_POS = 2

        START_POSITION = 3850

        self.disable_led_check()

        self.logging.info(
            '*** Test Start: Testing quantify optical signal command (QOS) - ERROR_BAD_ARGS.')

        self.optical_channel_define(CHANNEL_0, LEFT_EDGE, RIGHT_EDGE)

        self.spectrometer_scan_measurement_parameters(
            INDEX_NR_0, INT_TIME_0, DELAY_TIME, EXCITATION_TIME_0, EXCITATION_MODE, WAVELENGTH_MIN, WAVELENGTH_MAX)

        self.spectrometer_scan_measurement_parameters(
            INDEX_NR_1, INT_TIME_1, DELAY_TIME, EXCITATION_TIME_1, EXCITATION_MODE, WAVELENGTH_MIN, WAVELENGTH_MAX)

        self.scan_spectrometer_channel(CHANNEL_0, DRY_SCAN, STEP_SIZE, NUM_OF_SPECTRA_PER_POS)

        self.scan_spectrometer_channel(CHANNEL_0, WET_SCAN, STEP_SIZE, NUM_OF_SPECTRA_PER_POS)

        output = self.quantify_optical_signal_error(
            CHANNEL_0, WAVELENGTH_BAND_INDEX, WAVELENGTH_MIN, WAVELENGTH_MAX,
            OPERATION_AVG_WITH_PEAK, ERROR_BAD_ARGS, START_POSITION)

        assert output, 'ERROR: Verifying ERROR_BAD_ARGS failed.'

        self.logging.info(
            '*** Test Complete: Testing quantify optical signal command (QOS) - ERROR_BAD_ARGS.')


    def test_QOS_command_error_divide_zero(self):
        ''' Test to verify QOS command - Error condition - V5P2-SSYSVRF-15004

            This test is testing error condition for the QOS command, ERROR_DIVIDE_ZERO, if 'ignoreDryScan' parameter
            is set to 1 and the operation is set to 2 (OPTICAL_SIGNAL_ANALYSIS_AVG_WITH_DIVISION).
            This automated test differs from the manual by skipping steps 7-9.  These steps calculated the channel edges
            with SCDLS, however this wasn't required to verify the requirement.

            The QOS command is highly dependent on other commands that need to run before it, so in order to test it
            the following API commands are sent to the instrument in this order:

                INS SPH 0
                INS OCCONFIG 0 500 4100
                INS SSCPARAM 0 50 2 52000 2 500 650
                INS SPSC 0 0 15 1
                INS SPDG 5 0 0
                INS SPSC 0 1 15 1
                INS SPDG 5 0 1
                INS QOS 0 0 550 600 2 0 0 0 1


        '''
        LEFT_EDGE = 3000
        RIGHT_EDGE = 4100

        EXCITATION_TIME_0 = 52000

        WAVELENGTH_MIN = 550
        WAVELENGTH_MAX = 600

        INT_TIME_0 = 50

        STEP_SIZE = 15
        NUM_OF_SPECTRA_PER_POS = 1

        self.disable_led_check()

        self.logging.info(
            '*** Test Start: Testing quantify optical signal command (QOS) - ERROR_DIVIDE_ZERO.')

        self.move_spectrometer_head()
        self.optical_channel_define(CHANNEL_0, LEFT_EDGE, RIGHT_EDGE)
        self.spectrometer_scan_measurement_parameters(
            INDEX_NR_0, INT_TIME_0, DELAY_TIME, EXCITATION_TIME_0, EXCITATION_MODE, WAVELENGTH_MIN, WAVELENGTH_MAX)

        self.scan_spectrometer_channel(CHANNEL_0, SPECTRO_DRY_SCAN, STEP_SIZE, NUM_OF_SPECTRA_PER_POS)
        self.get_spdg_raw_output(CHANNEL_0, SPECTRO_DRY_SCAN)

        self.scan_spectrometer_channel(CHANNEL_0, SPECTRO_WET_SCAN, STEP_SIZE, NUM_OF_SPECTRA_PER_POS)
        self.get_spdg_raw_output(CHANNEL_0, SPECTRO_WET_SCAN)

        output = self.quantify_optical_signal_error(CHANNEL_0, WAVELENGTH_BAND_INDEX, WAVELENGTH_MIN, WAVELENGTH_MAX,
                                                    OPERATION_AVG_WITH_DIVISION, ERROR_QOS_DIVIDE_ZERO, start_position=0,
                                                    stop_position=0, offset=0, ignore_dry_scan=1)

        assert output, '*** Assertion ERROR: Verifying ERROR_DIVIDE_ZERO failed.'

        self.logging.info(
            '*** Test Complete: Testing quantify optical signal command (QOS) - ERROR_DIVIDE_ZERO.')


    def test_QOS_command_error_invalid_start_stop_position(self):
        ''' Test to verify QOS command - Error condition - TC-457

            This test is testing error condition for the QOS command, ERROR_QOS_INVALID_START_STOP_RANGE.
            The software will not accept the QOS command if the optional start/stop range in the QOS
            command is wider than the start/stop range provided in OCCONFIG command.

            The QOS command is highly dependent on other commands that need to run before it, so in order to test it
            the following API commands are sent to the instrument in this order:

                OCCONFIG 0 3600 3750
                SSCPARAM 0 50 2 52 2 520 535
                SSCPARAM 1 30 2 12 2 520 535
                SPSC 0 0 10 2
                SPSC 0 1 10 2
                QOS 0 0 520 535 0 3650 3800


        '''

        LEFT_EDGE = 3600
        RIGHT_EDGE = 3750

        EXCITATION_TIME_0 = 52
        EXCITATION_TIME_1 = 12

        WAVELENGTH_MIN = 520
        WAVELENGTH_MAX = 535

        INT_TIME_0 = 50
        INT_TIME_1 = 30

        STEP_SIZE = 10
        NUM_OF_SPECTRA_PER_POS = 2

        START_POSITION = 3650
        STOP_POSITION = 3800


        self.disable_led_check()

        self.logging.info(
            '*** Test Start: Testing quantify optical signal command (QOS) - ERROR_QOS_INVALID_START_STOP_RANGE.')

        self.optical_channel_define(CHANNEL_0, LEFT_EDGE, RIGHT_EDGE)

        self.spectrometer_scan_measurement_parameters(
            INDEX_NR_0, INT_TIME_0, DELAY_TIME, EXCITATION_TIME_0, EXCITATION_MODE, WAVELENGTH_MIN, WAVELENGTH_MAX)

        self.spectrometer_scan_measurement_parameters(
            INDEX_NR_1, INT_TIME_1, DELAY_TIME, EXCITATION_TIME_1, EXCITATION_MODE, WAVELENGTH_MIN, WAVELENGTH_MAX)

        self.scan_spectrometer_channel(CHANNEL_0, DRY_SCAN, STEP_SIZE, NUM_OF_SPECTRA_PER_POS)

        self.scan_spectrometer_channel(CHANNEL_0, WET_SCAN, STEP_SIZE, NUM_OF_SPECTRA_PER_POS)

        output = self.quantify_optical_signal_error(
            CHANNEL_0, WAVELENGTH_BAND_INDEX, WAVELENGTH_MIN, WAVELENGTH_MAX,
            OPERATION_AVG_WITH_PEAK, ERROR_QOS_INVALID_START_STOP_RANGE, START_POSITION, STOP_POSITION)

        assert output, 'ERROR: Verifying ERROR_QOS_INVALID_START_STOP_RANGE failed.'

        self.logging.info(
            '*** Test Complete: Testing quantify optical signal command (QOS) - ERROR_QOS_INVALID_START_STOP_RANGE.')


    def test_QOS_command_error_calculations(self):
        ''' Test to verify QOS command - Error condition - TC-458

            This test is testing error condition for the QOS command, ERROR_SPECTROMETER_INVALID_WAVELENGTH.
            The software will return an error if quantification of the optical signal spectrum using
            Averaging method has failed - min and max wavelength range for the QOS command is bigger
            than the wavelength range defined when calling the SSCPARAM command.

            The QOS command is highly dependent on other commands that need to run before it, so in order to test it
            the following API commands are sent to the instrument in this order:

                OCCONFIG 0 3600 3750
                SSCPARAM 0 50 2 52 2 520 535
                SSCPARAM 1 30 2 12 2 520 535
                SPSC 0 0 10 2
                SPSC 0 1 10 2
                QOS 0 0 515 540 0 3650 3800


        '''

        LEFT_EDGE = 3600
        RIGHT_EDGE = 3750

        EXCITATION_TIME_0 = 52
        EXCITATION_TIME_1 = 12
        EXCITATION_TIME_2 = 4

        WAVELENGTH_MIN = 520
        WAVELENGTH_MAX = 535

        INT_TIME_0 = 50
        INT_TIME_1 = 30
        INT_TIME_2 = 20

        STEP_SIZE = 10
        NUM_OF_SPECTRA_PER_POS = 3

        START_POSITION = 3600
        STOP_POSITION = 3750

        WAVELENGTH_MIN_QOS = 515
        WAVELENGTH_MAX_QOS = 540

        self.disable_led_check()

        self.logging.info(
            '*** Test Start: Testing quantify optical signal command (QOS) - ERROR_SPECTROMETER_INVALID_WAVELENGTH.')

        self.optical_channel_define(CHANNEL_0, LEFT_EDGE, RIGHT_EDGE)

        self.spectrometer_scan_measurement_parameters(
            INDEX_NR_0, INT_TIME_0, DELAY_TIME, EXCITATION_TIME_0, EXCITATION_MODE, WAVELENGTH_MIN, WAVELENGTH_MAX)

        self.spectrometer_scan_measurement_parameters(
            INDEX_NR_1, INT_TIME_1, DELAY_TIME, EXCITATION_TIME_1, EXCITATION_MODE, WAVELENGTH_MIN, WAVELENGTH_MAX)

        self.spectrometer_scan_measurement_parameters(
            INDEX_NR_2, INT_TIME_2, DELAY_TIME, EXCITATION_TIME_2, EXCITATION_MODE, WAVELENGTH_MIN, WAVELENGTH_MAX)

        self.scan_spectrometer_channel(CHANNEL_0, DRY_SCAN, STEP_SIZE, NUM_OF_SPECTRA_PER_POS)

        self.scan_spectrometer_channel(CHANNEL_0, WET_SCAN, STEP_SIZE, NUM_OF_SPECTRA_PER_POS)

        output = self.quantify_optical_signal_error(
            CHANNEL_0, WAVELENGTH_BAND_INDEX, WAVELENGTH_MIN_QOS, WAVELENGTH_MAX_QOS,
            OPERATION_AVG_WITH_PEAK, ERROR_SPECTROMETER_INVALID_WAVELENGTH,
            self.qos_start_pos_correction(START_POSITION, LEFT_EDGE), self.qos_stop_pos_correction(STOP_POSITION, RIGHT_EDGE))

        assert output, 'ERROR: Verifying ERROR_SPECTROMETER_INVALID_WAVELENGTH failed.'

        self.logging.info(
            '*** Test Complete: Testing quantify optical signal command (QOS) - ERROR_SPECTROMETER_INVALID_WAVELENGTH.')


    def test_QOS_command_error_uses_different_spectrometer_meas_params(self):
        ''' Test to verify QOS command - Error condition

            This test is testing error condition for the QOS command, The command to calculate optical
            signal shall verify that the data within the spectrum buffers provided used the same spectrometer
            measurement parameters.

            Here we verify that if different parameters are used the QOS command should throw an error.

            The QOS command is highly dependent on other commands that need to run before it, so in order to test it
            the following API commands are sent to the instrument in this order:

                OCCONFIG 0 3700 3850
                SSCPARAM 0 50 2 52 2 540 560
                SPSC 0 0 10 1
                SSCPARAM 0 50 2 52 2 520 540
                SPSC 0 1 10 1
                QOS 0 0 540 560 0 3750 3800

        '''
        self.disable_led_check()

        LEFT_EDGE = 3700
        RIGHT_EDGE = 3850

        EXCITATION_TIME_0 = 52

        WAVELENGTH_MIN = 540
        WAVELENGTH_MAX = 560
        WAVELENGTH_MIN_NEW = 520
        WAVELENGTH_MAX_NEW = 540

        INT_TIME_0 = 50

        STEP_SIZE = 10
        NUM_OF_SPECTRA_PER_POS = 1

        START_POSITION = 3750
        STOP_POSITION = 3800


        self.logging.info('*** Test Start: Testing quantify optical signal command (QOS) - Different sscparams max min wavelengths.')

        self.optical_channel_define(CHANNEL_0, LEFT_EDGE, RIGHT_EDGE)

        self.spectrometer_scan_measurement_parameters(
            INDEX_NR_0, INT_TIME_0, DELAY_TIME, EXCITATION_TIME_0, EXCITATION_MODE, WAVELENGTH_MIN, WAVELENGTH_MAX)

        # Handles issue with motor still being busy.
        self.sleep(2.)

        self.scan_spectrometer_channel(CHANNEL_0, DRY_SCAN, STEP_SIZE, NUM_OF_SPECTRA_PER_POS)

        self.spectrometer_scan_measurement_parameters(
            INDEX_NR_0, INT_TIME_0, DELAY_TIME, EXCITATION_TIME_0, EXCITATION_MODE, WAVELENGTH_MIN_NEW, WAVELENGTH_MAX_NEW)

        # Handles issue with motor still being busy.
        self.sleep(2.)

        self.scan_spectrometer_channel(CHANNEL_0, WET_SCAN, STEP_SIZE, NUM_OF_SPECTRA_PER_POS)

        output = self.quantify_optical_signal_error(
            CHANNEL_0, WAVELENGTH_BAND_INDEX, WAVELENGTH_MIN, WAVELENGTH_MAX,
            OPERATION_AVG_WITH_PEAK, ERROR_SPECTROMETER_INVALID_WAVELENGTH,
            self.qos_start_pos_correction(START_POSITION, LEFT_EDGE), self.qos_stop_pos_correction(STOP_POSITION, RIGHT_EDGE))

        assert output, 'ERROR: Verifying same spectrometer measurement parameters should be used.'

        self.logging.info('*** Test Complete: Testing quantify optical signal command (QOS) - Different sscparams max min wavelengths.')


    def test_QOS_command_error_uses_different_spsc_meas_params(self):
        ''' Test to verify QOS command - Error condition

            This test is testing error condition for the QOS command, The command to calculate optical
            signal shall verify that the data within the spectrum buffers provided used the same spectrometer
            measurement parameters.

            The QOS command is highly dependent on other commands that need to run before it, so in order to test it
            the following API commands are sent to the instrument in this order:

                OCCONFIG 0 3700 3850
                SSCPARAM 0 50 2 52 2 540 560
                SPSC 0 0 15 1
                SSCPARAM 0 50 2 52 2 540 560
                SPSC 0 1 10 1
                QOS 0 0 540 560 0 3750 3800

        '''
        self.disable_led_check()

        LEFT_EDGE = 3700
        RIGHT_EDGE = 3850

        EXCITATION_TIME_0 = 52

        WAVELENGTH_MIN = 540
        WAVELENGTH_MAX = 560

        INT_TIME_0 = 50

        STEP_SIZE = 10
        STEP_SIZE_ERR = 15
        NUM_OF_SPECTRA_PER_POS = 1

        START_POSITION = 3750
        STOP_POSITION = 3800

        self.logging.info(
            '*** Test Start: Testing quantify optical signal command (QOS) - Different wet/dry step sizes.')

        self.optical_channel_define(CHANNEL_0, LEFT_EDGE, RIGHT_EDGE)

        self.spectrometer_scan_measurement_parameters(
            INDEX_NR_0, INT_TIME_0, DELAY_TIME, EXCITATION_TIME_0, EXCITATION_MODE, WAVELENGTH_MIN, WAVELENGTH_MAX)

        # Handles issue with motor still being busy.
        self.sleep(2.)

        self.scan_spectrometer_channel(CHANNEL_0, DRY_SCAN, STEP_SIZE_ERR, NUM_OF_SPECTRA_PER_POS)

        self.spectrometer_scan_measurement_parameters(
            INDEX_NR_0, INT_TIME_0, DELAY_TIME, EXCITATION_TIME_0, EXCITATION_MODE, WAVELENGTH_MIN, WAVELENGTH_MAX)

        # Handles issue with motor still being busy.
        self.sleep(2.)

        self.scan_spectrometer_channel(CHANNEL_0, WET_SCAN, STEP_SIZE, NUM_OF_SPECTRA_PER_POS)

        output = self.quantify_optical_signal_error(
            CHANNEL_0, WAVELENGTH_BAND_INDEX, WAVELENGTH_MIN, WAVELENGTH_MAX,
            OPERATION_AVG_WITH_PEAK, ERROR_SCANS_NOT_MATCHING,
            self.qos_start_pos_correction(START_POSITION, LEFT_EDGE), self.qos_stop_pos_correction(STOP_POSITION, RIGHT_EDGE))

        assert output, 'ERROR: Verifying same spectrometer measurement parameters should be used.'

        self.logging.info(
            '*** Test Complete: Testing quantify optical signal command (QOS) - Different wet/dry step sizes.')
