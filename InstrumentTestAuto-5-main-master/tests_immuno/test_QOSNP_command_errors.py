'''
Testing Immuno Assay - focusing on QOSNP command error conditions.

Created on 27th of February 2020

@author: TP

Check QOSNP Errors

Ref: 8256 0596 Embedded Application APIs

'''

from __future__ import absolute_import
from framework.application import application
from framework.GPIO.gpio_constants import LED_LOOKUP
from framework.immuno.base_test_immuno import BaseTestImmuno
from framework.immuno.immuno_calculations import TestQOSCalculations

from framework.immuno.immuno_constants import (CHANNEL_0, ERROR_PIXEL_BINNING, ERROR_MISSING_SCANNED_DATA,
                                               ERROR_INVALID_INTEGRATION_TIME, ERROR_SCANS_NOT_MATCHING,
                                               ERROR_BAD_ARGS)


LEFT_EDGE = 3400
RIGHT_EDGE = 4100

WAVELENGTH_MIN = 520
WAVELENGTH_MAX = 540
WAVELENGTH_MIN_ERROR = 540
WAVELENGTH_MAX_ERROR = 560

STEP_SIZE = 15
STEP_SIZE_ERROR = 5

NUM_OF_SPECTRA_PER_POS = 3
NUM_OF_SPECTRA_PER_POS_1 = 1

INT_TIME_0 = 50
INT_TIME_1 = 25
INT_TIME_2 = 5

INDEX_NR_0 = 0
INDEX_NR_1 = 1
INDEX_NR_2 = 2
        
DELAY_TIME = 2
EXCITATION_MODE = 2
        
EXCITATION_TIME_0 = 52
EXCITATION_TIME_1 = 12
EXCITATION_TIME_2 = 4
        
DRY_SCAN = 0
WET_SCAN = 1
        
WAVEBAND_INDEX = 0
        
NUM_OF_PIXELS = 1
NOMINAL_WAVELENGTH = 530


class TestQOSNPCmdError(BaseTestImmuno):
    
    TQOSC = TestQOSCalculations()


    @classmethod
    def setup_class(cls):
        pass # Performed as part of "test setup"


    @classmethod
    def teardown_class(cls):
        pass # Performed as part of "test teardown"


    def setup(self):
        """ Power cycle the instrument between tests to clear out the buffer.
        """
        super(TestQOSNPCmdError, self).setup_class()
        super(TestQOSNPCmdError, self).setup()


    def teardown(self):
        """ Power cycle the instrument between tests to clear out the buffer.
        """
        super(TestQOSNPCmdError, self).teardown_class()


    def test_QOSNP_command_error_scans_not_matching_wet(self):
        ''' Test to verify QOSNP command - Error condition.

            This test is testing error condition for the QOSNP command, ERROR_SCANS_NOT_MATCHING.
            Dry/Fluoroscence spectrometer scan only performed before executing QOSNP command.
            
            The QOSNP command is highly dependent on other commands that need to run before it,
            so in order to test it the following API commands are sent to the instrument in this order:

            
            OCCONFIG 0 3400 4100
            SSCPARAM 0 50 2 52 2 520 540
            SPSC 0 0 10 1
            QOSNP 0 0 1 530

        '''
        
        self.disable_led_check()

        self.logging.info(
            '*** Test Start: Testing quantify optical signal command (QOSNP) - ERROR_SCANS_NOT_MATCHING - WET.')

        self.optical_channel_define(CHANNEL_0, LEFT_EDGE, RIGHT_EDGE)

        self.spectrometer_scan_measurement_parameters(
            INDEX_NR_0, INT_TIME_0, DELAY_TIME, EXCITATION_TIME_0, EXCITATION_MODE, WAVELENGTH_MIN, WAVELENGTH_MAX)
        
        # Handles issue with motor still being busy.
        self.sleep(2.)

        self.scan_spectrometer_channel(CHANNEL_0, DRY_SCAN, STEP_SIZE, NUM_OF_SPECTRA_PER_POS)
        
        self.delay()
        
        output = self.quantify_optical_signal_np_specific_error(
            CHANNEL_0, WAVEBAND_INDEX, NUM_OF_PIXELS, NOMINAL_WAVELENGTH, ERROR_SCANS_NOT_MATCHING)

        assert output, 'ERROR: Verifying ERROR_SCANS_NOT_MATCHING - WET failed.'

        self.logging.info(
            '*** Test Complete: Testing quantify optical signal command (QOSNP) - ERROR_SCANS_NOT_MATCHING - WET.')


    def test_QOSNP_command_error_scans_not_matching_dark(self):
        ''' Test to verify QOSNP command - Error condition.

            This test is testing error condition for the QOSNP command, ERROR_SCANS_NOT_MATCHING.
            Wet/Fluoroscence spectrometer scan only performed before executing QOSNP command.

            The QOSNP command is highly dependent on other commands that need to run before it,
            so in order to test it the following API commands are sent to the instrument in this order:

            
            OCCONFIG 0 3400 4100
            SSCPARAM 0 50 2 52 2 520 540
            SPSC 0 1 10 1
            QOSNP 0 0 1 530

        '''
        
        self.disable_led_check()

        self.logging.info(
            '*** Test Start: Testing quantify optical signal command (QOSNP) - ERROR_SCANS_NOT_MATCHING - DARK.')

        self.optical_channel_define(CHANNEL_0, LEFT_EDGE, RIGHT_EDGE)

        self.spectrometer_scan_measurement_parameters(
            INDEX_NR_0, INT_TIME_0, DELAY_TIME, EXCITATION_TIME_0, EXCITATION_MODE, WAVELENGTH_MIN, WAVELENGTH_MAX)
        
        # Handles issue with motor still being busy.
        self.sleep(2.)

        self.scan_spectrometer_channel(CHANNEL_0, WET_SCAN, STEP_SIZE, NUM_OF_SPECTRA_PER_POS)
        
        self.delay()
        
        output = self.quantify_optical_signal_np_specific_error(
            CHANNEL_0, WAVEBAND_INDEX, NUM_OF_PIXELS, NOMINAL_WAVELENGTH, ERROR_SCANS_NOT_MATCHING)

        assert output, 'ERROR: Verifying ERROR_SCANS_NOT_MATCHING - DARK failed.'

        self.logging.info(
            '*** Test Complete: Testing quantify optical signal command (QOSNP) - ERROR_SCANS_NOT_MATCHING - DARK.')


    def test_QOSNP_command_error_invalid_int_time(self):
        ''' Test to verify QOSNP command - Error condition.

            This test is testing error condition for the QOSNP command, ERROR_INVALID_INTEGRATION_TIME.
            The software will not accept the QOSNP command if the SSCPARAM commands are executed with
            wrong order of integration times.

            The integration times in the SSCPARAM command should go from highest to lowest.
            50 -> 40 -> 60 should trigger invalid integration times error.

            The QOS command is highly dependent on other commands that need to run before it,
            so in order to test it the following API commands are sent to the instrument in this order:

                OCCONFIG 0 3400 4100
                SSCPARAM 0 50 2 52 2 520 540
                SSCPARAM 1 40 2 12 2 520 540
                SSCPARAM 2 60 2 4 2 520 540
                SPSC 0 0 10 3
                SPSC 0 1 10 3
                QOSNP 0 0 1 530 

        '''

        INT_TIME_MID = 50
        INT_TIME_LOW = 40
        INT_TIME_HIGH = 60
        
        self.disable_led_check()
        
        self.logging.info(
            '*** Test Start: Testing quantify optical signal command (QOSNP) - ERROR_INVALID_INTEGRATION_TIME.')

        self.optical_channel_define(CHANNEL_0, LEFT_EDGE, RIGHT_EDGE)

        self.spectrometer_scan_measurement_parameters(
            INDEX_NR_0, INT_TIME_MID, DELAY_TIME, EXCITATION_TIME_0, EXCITATION_MODE, WAVELENGTH_MIN, WAVELENGTH_MAX)

        self.spectrometer_scan_measurement_parameters(
            INDEX_NR_1, INT_TIME_LOW, DELAY_TIME, EXCITATION_TIME_1, EXCITATION_MODE, WAVELENGTH_MIN, WAVELENGTH_MAX)

        self.spectrometer_scan_measurement_parameters(
            INDEX_NR_2, INT_TIME_HIGH, DELAY_TIME, EXCITATION_TIME_2, EXCITATION_MODE, WAVELENGTH_MIN, WAVELENGTH_MAX)

        self.scan_spectrometer_channel(CHANNEL_0, DRY_SCAN, STEP_SIZE, NUM_OF_SPECTRA_PER_POS)
        
        self.turn_on_led(LED_LOOKUP["LED_0"])
        
        self.delay()

        self.scan_spectrometer_channel(CHANNEL_0, WET_SCAN, STEP_SIZE, NUM_OF_SPECTRA_PER_POS)

        output = self.quantify_optical_signal_np_specific_error(
            CHANNEL_0, WAVEBAND_INDEX, NUM_OF_PIXELS, NOMINAL_WAVELENGTH, ERROR_INVALID_INTEGRATION_TIME)

        assert output, 'ERROR: Verifying ERROR_INVALID_INTEGRATION_TIME failed.'

        self.logging.info(
            '*** Test Complete: Testing quantify optical signal command (QOSNP) - ERROR_INVALID_INTEGRATION_TIME.')


    def test_QOSNP_command_error_bad_args(self):
        ''' Test to verify QOSNP command - Error condition.

            This test is testing error condition for the QOSNP command, ERROR_BAD_ARGS.
            The software will not accept the command if the QOSNP command has incorrect number
            of arguments or invalid value and will return the error: ERROR_BAD_ARGS

            Testing by not parsing in the nominal wavelength parameter.

            The QOSNP command is highly dependent on other commands that need to run before it,
            so in order to test it the following API commands are sent to the instrument in this order:
            
                OCCONFIG 0 3400 4100
                SSCPARAM 0 50 2 52 2 520 540
                SSCPARAM 1 25 2 12 2 520 540
                SSCPARAM 2 5 2 4 2 520 540
                SPSC 0 0 15 3
                SPSC 0 1 15 3
                QOSNP 0 0 1

        '''
        
        NOMINAL_WAVELENGTH = ''
        
        self.disable_led_check()
        
        self.logging.info(
            '*** Test Start: Testing quantify optical signal command (QOSNP) - ERROR_BAD_ARGS.')

        self.optical_channel_define(CHANNEL_0, LEFT_EDGE, RIGHT_EDGE)

        self.spectrometer_scan_measurement_parameters(
            INDEX_NR_0, INT_TIME_0, DELAY_TIME, EXCITATION_TIME_0, EXCITATION_MODE, WAVELENGTH_MIN, WAVELENGTH_MAX)

        self.spectrometer_scan_measurement_parameters(
            INDEX_NR_1, INT_TIME_1, DELAY_TIME, EXCITATION_TIME_1, EXCITATION_MODE, WAVELENGTH_MIN, WAVELENGTH_MAX)
        
        self.spectrometer_scan_measurement_parameters(
            INDEX_NR_2, INT_TIME_2, DELAY_TIME, EXCITATION_TIME_2, EXCITATION_MODE, WAVELENGTH_MIN, WAVELENGTH_MAX)

        self.scan_spectrometer_channel(CHANNEL_0, DRY_SCAN, STEP_SIZE, NUM_OF_SPECTRA_PER_POS)
        
        self.turn_on_led(LED_LOOKUP["LED_0"])
        
        self.delay()

        self.scan_spectrometer_channel(CHANNEL_0, WET_SCAN, STEP_SIZE, NUM_OF_SPECTRA_PER_POS)

        output = self.quantify_optical_signal_np_specific_error(
            CHANNEL_0, WAVEBAND_INDEX, NUM_OF_PIXELS, NOMINAL_WAVELENGTH, ERROR_BAD_ARGS)

        assert output, 'ERROR: Verifying ERROR_BAD_ARGS failed.'

        self.logging.info(
            '*** Test Complete: Testing quantify optical signal command (QOSNP) - ERROR_BAD_ARGS.')
        
        
    def test_QOSNP_command_missing_scanned_data(self):
        ''' Test to verify QOSNP command - Error condition.

            This test is testing error condition for the QOSNP command, ERROR_MISSING_SCANNED_DATA.
            The software will not accept the command if the QOSNP command has either wet or dry
            empty data buffers and will return the error: ERROR_MISSING_SCANNED_DATA

            Testing by not sending wet and dry SPSC command

            The QOSNP command is highly dependent on other commands that need to run before it,
            so in order to test it the following API commands are sent to the instrument in this order:
            
                OCCONFIG 0 3400 4100
                SSCPARAM 0 50 2 52 2 520 540
                SSCPARAM 1 25 2 12 2 520 540
                SSCPARAM 2 5 2 4 2 520 540
                QOSNP 0 0 1 530

        '''
        
        self.disable_led_check()
        
        self.logging.info(
            '*** Test Start: Testing quantify optical signal command (QOSNP) - ERROR_MISSING_SCANNED_DATA.')

        self.optical_channel_define(CHANNEL_0, LEFT_EDGE, RIGHT_EDGE)

        self.spectrometer_scan_measurement_parameters(
            INDEX_NR_0, INT_TIME_0, DELAY_TIME, EXCITATION_TIME_0, EXCITATION_MODE, WAVELENGTH_MIN, WAVELENGTH_MAX)

        self.spectrometer_scan_measurement_parameters(
            INDEX_NR_1, INT_TIME_1, DELAY_TIME, EXCITATION_TIME_1, EXCITATION_MODE, WAVELENGTH_MIN, WAVELENGTH_MAX)
        
        self.spectrometer_scan_measurement_parameters(
            INDEX_NR_2, INT_TIME_2, DELAY_TIME, EXCITATION_TIME_2, EXCITATION_MODE, WAVELENGTH_MIN, WAVELENGTH_MAX)

        output = self.quantify_optical_signal_np_specific_error(
            CHANNEL_0, WAVEBAND_INDEX, NUM_OF_PIXELS, NOMINAL_WAVELENGTH, ERROR_MISSING_SCANNED_DATA)

        assert output, 'ERROR: Verifying ERROR_MISSING_SCANNED_DATA failed.'

        self.logging.info(
            '*** Test Complete: Testing quantify optical signal command (QOSNP) - ERROR_MISSING_SCANNED_DATA.')


    def test_QOSNP_command_pixel_binning(self):
        ''' Test to verify QOSNP command - Error condition.

            This test is testing error condition for the QOSNP command, ERROR_PIXEL_BINNING
            The software will not accept the command when the wavelength required
            for calculations is not available and will report the error:
            ERROR_PIXEL_BINNING

            Testing by looking for a nominal wavelength right at the end of the scanned wavelengths.

            The QOSNP command is highly dependent on other commands that need to run before it,
            so in order to test it the following API commands are sent to the instrument in this order:
            
                OCCONFIG 0 3400 4100
                SSCPARAM 0 50 2 52 2 520 540
                SSCPARAM 1 25 2 12 2 520 540
                SSCPARAM 2 5 2 4 2 520 540
                SPSC 0 0 15 3
                SPSC 0 1 15 3
                QOSNP 0 0 1 523 0 0

        '''
        
        NOMINAL_WAVELENGTH = 540
        TOLERANCE_ZERO = 0
        
        self.disable_led_check()
        
        self.logging.info(
            '*** Test Start: Testing quantify optical signal command (QOSNP) - ERROR_PIXEL_BINNING.')

        self.optical_channel_define(CHANNEL_0, LEFT_EDGE, RIGHT_EDGE)

        self.spectrometer_scan_measurement_parameters(
            INDEX_NR_0, INT_TIME_0, DELAY_TIME, EXCITATION_TIME_0, EXCITATION_MODE, WAVELENGTH_MIN, WAVELENGTH_MAX)

        self.spectrometer_scan_measurement_parameters(
            INDEX_NR_1, INT_TIME_1, DELAY_TIME, EXCITATION_TIME_1, EXCITATION_MODE, WAVELENGTH_MIN, WAVELENGTH_MAX)
        
        self.spectrometer_scan_measurement_parameters(
            INDEX_NR_2, INT_TIME_2, DELAY_TIME, EXCITATION_TIME_2, EXCITATION_MODE, WAVELENGTH_MIN, WAVELENGTH_MAX)
        
        self.scan_spectrometer_channel(CHANNEL_0, DRY_SCAN, STEP_SIZE, NUM_OF_SPECTRA_PER_POS)
        
        self.turn_on_led(LED_LOOKUP["LED_0"])
        
        self.delay()

        self.scan_spectrometer_channel(CHANNEL_0, WET_SCAN, STEP_SIZE, NUM_OF_SPECTRA_PER_POS)

        output = self.quantify_optical_signal_np_specific_error(
            CHANNEL_0, WAVEBAND_INDEX, NUM_OF_PIXELS, NOMINAL_WAVELENGTH, ERROR_PIXEL_BINNING, tolerance=TOLERANCE_ZERO)

        assert output, 'ERROR: Verifying ERROR_PIXEL_BINNING failed.'

        self.logging.info(
            '*** Test Complete: Testing quantify optical signal command (QOSNP) - ERROR_PIXEL_BINNING.')

        
    def test_QOSNP_command_different_step_size(self):
        ''' Test to verify QOSNP command - Error condition.

            This test is testing error condition for the QOSNP command, ERROR_MISSING_SCANNED_DATA.
            The software will not accept the command if the QOSNP command has either wet or dry
            empty data buffers and will return the error: ERROR_MISSING_SCANNED_DATA

            Testing by not sending wet and dry SPSC command

            The QOSNP command is highly dependent on other commands that need to run before it,
            so in order to test it the following API commands are sent to the instrument in this order:
            
                OCCONFIG 0 3400 4100
                SSCPARAM 0 50 2 52 2 520 540
                SPSC 0 0 15 1
                SPSC 0 1 5 1
                QOSNP 0 0 1 530

        '''
        
        self.disable_led_check()
        
        self.logging.info(
            '*** Test Start: Testing quantify optical signal command (QOSNP) - DIFFERENT DRY/WET STEP SIZE.')

        self.optical_channel_define(CHANNEL_0, LEFT_EDGE, RIGHT_EDGE)

        self.spectrometer_scan_measurement_parameters(
            INDEX_NR_0, INT_TIME_0, DELAY_TIME, EXCITATION_TIME_0, EXCITATION_MODE, WAVELENGTH_MIN, WAVELENGTH_MAX)
        
        # Handles issue with motor still being busy.
        self.sleep(2.)
        
        self.scan_spectrometer_channel(CHANNEL_0, DRY_SCAN, STEP_SIZE, NUM_OF_SPECTRA_PER_POS_1)
        
        self.turn_on_led(LED_LOOKUP["LED_0"])
        
        self.delay()

        self.scan_spectrometer_channel(CHANNEL_0, WET_SCAN, STEP_SIZE_ERROR, NUM_OF_SPECTRA_PER_POS_1)

        output = self.quantify_optical_signal_np_specific_error(
            CHANNEL_0, WAVEBAND_INDEX, NUM_OF_PIXELS, NOMINAL_WAVELENGTH, ERROR_SCANS_NOT_MATCHING)

        assert output, 'ERROR: Verifying ERROR_MISSING_SCANNED_DATA failed.'

        self.logging.info(
            '*** Test Complete: Testing quantify optical signal command (QOSNP) - DIFFERENT DRY/WET STEP SIZE')


    def test_QOSNP_command_different_spectra_per_position(self):
        ''' Test to verify QOSNP command - Error condition.

            This test is testing error condition for the QOSNP command, ERROR_MISSING_SCANNED_DATA.
            The software will not accept the command if the QOSNP command has either wet or dry
            empty data buffers and will return the error: ERROR_MISSING_SCANNED_DATA

            Testing by not sending wet and dry SPSC command

            The QOSNP command is highly dependent on other commands that need to run before it,
            so in order to test it the following API commands are sent to the instrument in this order:
            
                OCCONFIG 0 3400 4100
                SSCPARAM 0 50 2 52 2 520 540
                SSCPARAM 0 25 2 52 2 520 540
                SSCPARAM 0 5 2 52 2 520 540
                SPSC 0 0 15 1
                SPSC 0 1 5 3
                QOSNP 0 0 1 530

        '''
        
        self.disable_led_check()
        
        self.logging.info(
            '*** Test Start: Testing quantify optical signal command (QOSNP) -  DIFFERENT DRY/WET NUM SPECTRA PER POS.')

        self.optical_channel_define(CHANNEL_0, LEFT_EDGE, RIGHT_EDGE)

        self.spectrometer_scan_measurement_parameters(
            INDEX_NR_0, INT_TIME_0, DELAY_TIME, EXCITATION_TIME_0, EXCITATION_MODE, WAVELENGTH_MIN, WAVELENGTH_MAX)
        
        self.spectrometer_scan_measurement_parameters(
            INDEX_NR_1, INT_TIME_1, DELAY_TIME, EXCITATION_TIME_1, EXCITATION_MODE, WAVELENGTH_MIN, WAVELENGTH_MAX)

        self.spectrometer_scan_measurement_parameters(
            INDEX_NR_2, INT_TIME_2, DELAY_TIME, EXCITATION_TIME_2, EXCITATION_MODE, WAVELENGTH_MIN, WAVELENGTH_MAX)
        
        self.scan_spectrometer_channel(CHANNEL_0, DRY_SCAN, STEP_SIZE, NUM_OF_SPECTRA_PER_POS_1)
        
        self.turn_on_led(LED_LOOKUP["LED_0"])
        
        self.delay()

        self.scan_spectrometer_channel(CHANNEL_0, WET_SCAN, STEP_SIZE, NUM_OF_SPECTRA_PER_POS)

        output = self.quantify_optical_signal_np_specific_error(
            CHANNEL_0, WAVEBAND_INDEX, NUM_OF_PIXELS, NOMINAL_WAVELENGTH, ERROR_SCANS_NOT_MATCHING)

        assert output, 'ERROR: Verifying ERROR_MISSING_SCANNED_DATA failed.'

        self.logging.info(
            '*** Test Complete: Testing quantify optical signal command (QOSNP) - DIFFERENT DRY/WET NUM SPECTRA PER POS.')
