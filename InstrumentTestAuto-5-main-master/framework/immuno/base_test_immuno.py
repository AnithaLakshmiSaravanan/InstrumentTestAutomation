"""
Basic class to incorporate methods needed for the new feature.
Milestone 1.3.1
Focusing on Immuno Assay

Ref: 8256 0596 Embedded Application APIs
Ref: S-RD-DOUT-00128 Immunoassay Workflow Definition Document

Created on 30th of May 2019

@author: TP, Dan Hagon
"""

from __future__ import absolute_import
import re
import time

import numpy

from framework.config.ui_strings import UI_STRINGS
from framework.test.nottest import nottest

from framework.GPIO.gpio_constants import LED_PIN_RANGE, LED_SAMPLE_PIN_RANGE
from framework.GPIO.servo_driver import set_OHCT_position
from framework.application import application
from framework.assay_general.Audit_Log_List import AuditLogList
from framework.assay_general.Audit_Log_Mes_File import AuditLogFile
from framework.assay_general.Lot_File import LotFileFromDevice
from framework.assay_general.TR_File import TestResultFile
from framework.assay_general.TR_List import TestResultList
from framework.assay_general.constants import (DELAY_INDICATOR,
                                               CLOSE_DOOR_INDICATOR, FMOV_TIMEOUT, FINGER_STICK_BLOOD,
                                               DOOR_CLOSE_TIMEOUT_ERROR, XMSG_COMMAND_COMPLETE,
                                               ERROR_INVALID_SAMPLE, AUDITLOG, PVREL_INDICATOR,
                                               FMIX_COMMAND_INDICATOR, LOT_FILE,
                                               SPECTRO_COMMAND_COMPLETE, FLUID_COMMAND_COMPLETE)
from framework.immuno.immuno_calculations import TestQOSCalculations
from framework.immuno.immuno_constants import (CHANNEL_SUBTRACTION_STATUS_OK, ERROR_EEPROM_WRITE_FAIL,
                                               ERROR_MEASUREMENT_STRUCTURE_CRC_FAIL,
                                               OCCONFIG_OK_MESSAGE, SSCPARAM_OK_MESSAGE, QOS_OK_MESSAGE,
                                               OPTICAL_SIGNAL_CORRECT_OK_MESSAGE,
                                               SPECTRO_SCAN_RESULT, EDGEDETECT_OK_MESSAGE,
                                               LED_AS_WHITE_VALUE, LED_AS_WHITE_VALUE_0, LED_AS_WHITE_VALUE_1,
                                               LED_AS_WHITE_VALUE_2, LED_AS_WHITE_VALUE_3, LED_AS_OFF_VALUE,
                                               LED_AS_LOW_WHITE_VALUE_0, LED_AS_LOW_WHITE_VALUE_1,
                                               LED_AS_LOW_WHITE_VALUE_2, LED_AS_LOW_WHITE_VALUE_3,
                                               OHCTMOV_COMMAND_ACCEPTED, ERROR_QOSNP_COMMAND, QOSNP_OK_MESSAGE,
                                               ERROR_BAD_ARGS, ERROR_LOTFILE_CAL_CURVE_OUT_OF_RANGE, ERROR_QOS_COMMAND,
                                               ERROR, ERROR_THRESHOLD_RANGE_SENSITIVITY_MAX_DIFF_EXCEEDED, OK_STATUS,
                                               ERROR_AOS_BEYOND_ALLOWED_VARIATION_LIMIT,
                                               FLUID_POSITION_2, FLUID_POSITION_3, FMOV_ALL_BLADDERS_TARGET_TWO,
                                               FMOV_ALL_BLADDERS_TARGET_THREE, FLUID_MOVEMENT_WAIT,
                                               ERROR_AOS_INVALID_QOS_VALUE, ERROR_COMMAND_TIMEOUT,
                                               ERROR_THRESHOLD_HIGH_SENSITIVITY_MAX_DIFF_EXCEEDED,
                                               SPECTRO_CALC_AND_SET_FLUORO_CORR_COMPLETE,
                                               ERROR_THRESHOLD_MAX_DIFF_EXCEEDED, QC_LOW_LOT_NUMBER_DDIMER_SCHEME1,
                                               IGNORE_DRY_SCAN, USE_DRY_SCAN, SPATIAL_SCAN, ERROR_SPECTRO_COMMAND,
                                               FMOV_ALL_BLADDERS_TARGET_FOUR, FLUID_POSITION_4,
                                               LED_AS_COVID_WHITE_VALUE_0, LED_AS_COVID_WHITE_VALUE_2,
                                               LED_AS_COVID_WHITE_VALUE_1, LED_AS_COVID_WHITE_VALUE_3,
                                               LED_AS_COVID_LOW_WHITE_VALUE_2, LED_AS_COVID_LOW_WHITE_VALUE_1,
                                               LED_AS_COVID_LOW_WHITE_VALUE_3,
                                               )
from framework.inr.base_test_inr import BaseTestGeneral
from framework.inr.inr_constants import TOLERANCE
from framework.test.base_constants import SPECTROMETER_OPTICAL_BIAS
from framework.test.test import BaseTestCase

ERROR_IMMUNO_PROCESSING = [
    ERROR_LOTFILE_CAL_CURVE_OUT_OF_RANGE,
    ERROR_INVALID_SAMPLE,
    ERROR_THRESHOLD_RANGE_SENSITIVITY_MAX_DIFF_EXCEEDED]

MINIMAL_PAUSE = 1.5
MINIMAL_SPECTROMETER_PAUSE = 2
REGEXP_WAVELENGTHS = r'NAME:XMSG_SPECTRO_WAVELENGTHS_PRINT, PAYLOAD:{.*wavelengths: \[(.*)\]'
REGEXP_PIXEL_DATA = r'NAME:XMSG_SPECTRO_PRINT, PAYLOAD:{.*integrationTimeUs=(\d+).*pixelData: \[([^\]]*)\]'


class BaseTestImmuno(BaseTestGeneral):
    TQOSC = TestQOSCalculations()

    @classmethod
    def setup_class(cls, nfc_tag='', nfc_fail_hard=False, assay='immuno', **kwargs):
        super(BaseTestImmuno, cls).setup_class(nfc_tag=nfc_tag, nfc_fail_hard=nfc_fail_hard, assay=assay, **kwargs)

    def turn_on_led(self, led, value=LED_AS_WHITE_VALUE):
        self.strip.write_pot(led, value)

    def turn_off_led(self, led, value=LED_AS_OFF_VALUE):
        self.strip.write_pot(led, value)

    def _turn_on_varying_intensity_sample_leds(self, led_varying_intensity):
        # LEDs for channels 1, 2 and 3 as channel 0 is control solution.
        led_varying_intensity.reverse()
        for idx, led in enumerate(LED_PIN_RANGE):
            self.strip.write_pot(led, led_varying_intensity[idx])

    def _turn_on_sample_leds(self, value_0=LED_AS_WHITE_VALUE_0, value_1=LED_AS_WHITE_VALUE_1,
                             value_2=LED_AS_WHITE_VALUE_2, value_3=LED_AS_WHITE_VALUE_3):
        # LEDs for channels 1, 2 and 3 as channel 0 is control solution.
        led_varying_intensity = [value_3, value_2, value_1, value_0]
        for idx, led in enumerate(LED_PIN_RANGE):
            self.strip.write_pot(led, led_varying_intensity[idx])

    def _turn_on_low_sample_leds(self, value_0=LED_AS_LOW_WHITE_VALUE_0, value_1=LED_AS_LOW_WHITE_VALUE_1,
                                 value_2=LED_AS_LOW_WHITE_VALUE_2, value_3=LED_AS_LOW_WHITE_VALUE_3):
        # LEDs for channels 1, 2 and 3 as channel 0 is control solution.
        led_varying_intensity = [value_3, value_2, value_1, value_0]
        for idx, led in enumerate(LED_PIN_RANGE):
            self.strip.write_pot(led, led_varying_intensity[idx])

    def _turn_off_sample_leds(self, value=LED_AS_OFF_VALUE):
        # LEDs for channels 1, 2 and 3 as channel 0 is control solution.
        for led in LED_PIN_RANGE:
            self.strip.write_pot(led, value)

    def _turn_on_three_sample_leds(self, value_1=LED_AS_WHITE_VALUE_1, value_2=LED_AS_WHITE_VALUE_2,
                                   value_3=LED_AS_WHITE_VALUE_3):
        # LEDs for channels 1, 2 and 3.
        led_varying_intensity = [value_3, value_2, value_1]
        for idx, led in enumerate(LED_SAMPLE_PIN_RANGE):
            self.strip.write_pot(led, led_varying_intensity[idx])

    def _turn_off_three_sample_leds(self, value=LED_AS_OFF_VALUE):
        # LEDs for channels 1, 2 and 3 as channel 0 is control solution.
        for led in LED_SAMPLE_PIN_RANGE:
            self.strip.write_pot(led, value)

    def optical_channel_define(self, e_channel, left_edge, right_edge, wait_string=OCCONFIG_OK_MESSAGE, timeout=25):
        """OCCONFIG API command is used to set the positions of the optical channels, in step counts.

            :param int e_channel: The channel to set the position of 0-3

            :param int left_edge: The location (in steps) of the left edge of the channel 0-4000

            :param int right_edge: The location (in steps) of the right edge of the channel 0-4000

            :param string wait_string: string used to determine the end of the command

            :param int timeout: max time to check for result

            :return: Console output

        """

        cmd = application.optical_channel_define(e_channel, left_edge, right_edge)

        output = self.wait_for_serial_output(
            wait_string,
            wrapped_command=cmd,
            test_step=True,
            timeout=timeout
        )

        return output

    def get_optical_values(self):
        """GET_OPTICAL_VALUES API command is used to get the optical signals

            :return: Command String
        """

        cmd = application.get_optical_values()
        wait_string = OK_STATUS

        output = self.wait_for_serial_output(
            wait_string,
            wrapped_command=cmd,
            test_step=True,
            timeout=25
        )

        return output

    def spectrometer_scan_measurement_parameters(self, index_number=0, int_time=False, delay_time=20,
                                                 excitation_time=100,
                                                 excitation_mode=3, wavelength_min=515, wavelength_max=530,
                                                 dark_current_measure=None, sample_count=None):
        """ SSCPARAM API command is used to define the spectrometer parameters used for each
           measurement at a given scanning position during the spatial spectrometer scan.

            :param int index_number: Index of the spectrometer parameters to be modified (0-2).

            :param int int_time: The integration time to be used for the spectrometer measurement in ms (1-200).

            :param int delay_time: The delay period from measurement sequence to the
                                   start of the spectrometer integration (0-100000).

            :param int excitation_time: The time the excitation LED is enabled for (0-100000).

            :param int excitation_mode: The excitation mode for the measurement (0-3).

            :param int wavelength_min: Minimum wavelength to be sampled (500 - 650).

            :param int wavelength_max: Maximum wavelength to be sampled (500 - 650)

            :param int dark_current_measure: Selects dark current mode (0-2)

            :param int sample_count: Number of spectra samples to average (1-32)

            :return: console output
        """

        cmd = application.spectrometer_scan_measurement_parameters(index_number, int_time, delay_time, excitation_time,
                                                                   excitation_mode, wavelength_min, wavelength_max,
                                                                   dark_current_measure=dark_current_measure,
                                                                   sample_count=sample_count)

        wait_string = SSCPARAM_OK_MESSAGE
        output = self.wait_for_serial_output(
            wait_string,
            wrapped_command=cmd,
            test_step=True,
            timeout=25
        )

        # Motor needs time to perform actions - delay before sending next command.
        self.sleep(MINIMAL_SPECTROMETER_PAUSE)

        return output

    def scan_spectrometer_channel(self, e_channel, wet_scan, step_size='', num_of_spectra_per_pos='',
                                  wait_for=SPECTRO_SCAN_RESULT, high_to_low_integration_times='',
                                  number_of_dummy_scans='',
                                  clear_timestamps=True
                                  ):
        """SPSC API command for performing a spatial spectrometer scan within a pre-defined channel region.

            :param int e_channel: Channel to be scanned

            :param int wet_scan: 0 for False or 1 for True

            :param optional int step_size: Number of optics head steps between each series of measurements

            :param optional int num_of_spectra_per_pos: Number of spectrometer measurements to take at each position

            :param str wait_for: string to expect for command complete

            :param optional int high_to_low_integration_times: 0 for short to long, 1 for long to short

            :param optional int number_of_dummy_scans: 0-10 dummy scans done before real scans

            :param bool clear_timestamps: Strip timestamps from the returned logs

            :return: Console output

        """

        cmd = application.scan_spectrometer_channel(e_channel, wet_scan, step_size, num_of_spectra_per_pos,
                                                    high_to_low_integration_times, number_of_dummy_scans)

        return self.wait_for_serial_output(wait_for,
                                           wrapped_command=cmd,
                                           test_step=True,
                                           timeout=100,
                                           clear_timestamps=clear_timestamps,
                                           error_condition=ERROR_SPECTRO_COMMAND)

    def spectro_calc_and_set_fluoro_corr(self, target_result, channel, waveband, fluoro_corr_index):
        """Serial command interface for  SPECTRO_CALC_AND_SET_FLUORO_CORR

        Description: This command is used to
        calculate the fluorophore correction factors in case where the calibration strip response for the new
        fluorophore has a known expected response. This command shall divide the selected previously acquired optical
        signal by the expected result and store the result in the index specified by fluoro_corr_index in EEPROM.
        
        :param target_result: Expected result for the fluorophore calibration
        
        :param int channel: Channel to perform the calibration on
        
        :param int waveband: Waveband to perform the calibration on
        
        :param int fluoro_corr_index: Index to store the calculated result

        :return: console output

        """

        cmd = application.spectro_calc_and_set_fluoro_corr(target_result=target_result, channel=channel,
                                                           waveband=waveband, fluoro_corr_index=fluoro_corr_index)
        wait_string = SPECTRO_CALC_AND_SET_FLUORO_CORR_COMPLETE
        error_condition = [ERROR_EEPROM_WRITE_FAIL, ERROR_BAD_ARGS]

        output = self.wait_for_serial_output(
            wait_string,
            wrapped_command=cmd,
            test_step=True,
            timeout=25,
            error_condition=error_condition
        )

        return output

    def channel_subtraction(self, channel_a, waveband_a, channel_b, waveband_b, channel_result, waveband_result,
                            slope_1=None, slope_2=None, intercept_1=None, intercept_2=None, fluoro_ratio_index=None):
        """CHANNEL_SUBTRACTION API command is used to subtract one quantified optical signal (as produced by the QOS
        command) from another.  The API additionally provides slope and intercept parameters to apply linear
        correction to the values before and after the subtraction is performed.  Slope and intercept parameters must
        all be specified or none.

            :param int channel_a: The minuend channel (0-MAX_CHAN)

            :param int waveband_a: The minuend waveband (0-MAX_WAVEBAND)

            :param int channel_b: The subtrahend channel (0-MAX_CHAN)

            :param int waveband_b: The subtrahend waveband (0-MAX_WAVEBAND)

            :param int channel_result: The channel to store the result (0-MAX_CHAN)

            :param int waveband_result: The waveband to store the result (0-MAX_WAVEBAND)

            :param float slope_1: Slope applied before subtraction (0-100.0)

            :param float slope_2: Slope applied after subtraction (0-100.0)

            :param float intercept_1: Intercept applied before subtraction (0-100000.0)

            :param float intercept_2: Intercept applied after subtraction (0-100000.0)
            
            :param int fluoro_ratio_index: Index from which the fluorophore correction ratio is read 1-5
            
            :return: Console output or False if error condition is found.

        """

        cmd = application.channel_subtraction(channel_a, waveband_a,
                                              channel_b, waveband_b,
                                              channel_result, waveband_result,
                                              slope_1, slope_2, intercept_1, intercept_2,
                                              fluoro_ratio_index)
        wait_string = CHANNEL_SUBTRACTION_STATUS_OK
        error_condition = [ERROR_MEASUREMENT_STRUCTURE_CRC_FAIL, ERROR_BAD_ARGS]

        output = self.wait_for_serial_output(
            wait_string,
            wrapped_command=cmd,
            test_step=True,
            timeout=25,
            error_condition=error_condition
        )

        if not output:
            return False

        return output

    def spectrometer_edge_detect(self, assay_index, analysis_wavelength, channel_index, transition_type,
                                 offset1, offset2,
                                 range_start=None, range_end=None, expect_error=None):
        """ EDGEDETECT API for detecting edges on strip
            :param int assay_index: Assay which will be assigned the channel location
            :param int analysis_wavelength: Wavelength to be  analysed
            :param int channel_index: Assay channel for which the SCDLS parameters are written
            :param int transition_type: 0: light to dark / 1: dark to light
            :param float offset1: Offset to be added to the start position of the channel
            :param float offset2: Offset to be added to the stop position of the channel
            :param Optional float range_start: Start of the valid range for a detected edge before offsets are applied
            :param Optional float range_end: End of the valid range for a detected edge before offsets are applied
            :param Optional str expect_error: If set, expect the specific string instead of OK
            :return: Console output
        """
        cmd = application.spectrometer_edge_detect(assay_index, analysis_wavelength, channel_index, transition_type,
                                                   offset1, offset2, range_start, range_end)

        wait_string = EDGEDETECT_OK_MESSAGE
        if expect_error:
            wait_string = expect_error

        output = self.wait_for_serial_output(
            wait_string,
            wrapped_command=cmd,
            test_step=True,
            timeout=25
        )

        return output

    def quantify_optical_signal(self, assay_channel, wavelength_band_index, start_of_band,
                                end_of_band, operation, start_position=None, stop_position=None,
                                offset=None, dry_scan_not_used=None, truncate_low=None, truncate_high=None):
        """QOS API command is used to quantify the optical signal of a spectrum, generated by
            a fluorescence and a background measurement of the same type and producing a single
            value for each wavelength of interest.

            :param int assay_channel: The channel data to be analysed 0-3

            :param int wavelength_band_index: Index for band of interest to store signal optical values 0-1

            :param int start_of_band: Start wavelength of band 450-850

            :param int end_of_band: End wavelength of band 450 - 850

            :param int operation: Method of quantification 0 -2/
                              0 = subtraction
                              1 = division
                              2 = peak

            :param int start_position: Narrower start position 0 - 5000

            :param int stop_position: Narrower end position 0 - 5000

            :param int offset: Offset to add to the computed result

            :param int dry_scan_not_used: 0 if dry scan used otherwise 1

            :param int truncate_low: number of lowest values to be removed before averaging for each pixel

            :param int truncate_high: number of highest values to be removed before averaging for each pixel

            :return: Command String/ bool False if error condition is found.

        """

        cmd = application.quantify_optical_signal(assay_channel, wavelength_band_index, start_of_band,
                                                  end_of_band, operation, start_position, stop_position,
                                                  offset, dry_scan_not_used, truncate_low, truncate_high)

        wait_string = QOS_OK_MESSAGE
        output = self.wait_for_serial_output(
            wait_string,
            wrapped_command=cmd,
            test_step=False,
            timeout=25,
            error_condition=ERROR_QOS_COMMAND
        )

        if not output:
            return False

        return output

    def quantify_optical_signal_error(self, assay_channel, wavelength_band_index, start_of_band,
                                      end_of_band, operation, expected_error, start_position=None, stop_position=None,
                                      offset=None, ignore_dry_scan=None):
        """QOS API command is used to quantify the optical signal of a spectrum, generated by
            a fluorescence and a background measurement of the same type and producing a single
            value for each wavelength of interest.

            :param int assay_channel: The channel data to be analysed 0-3

            :param int wavelength_band_index: Index for band of interest to store signal optical values 0-1

            :param int start_of_band: Start wavelength of band 450-850

            :param int end_of_band: End wavelength of band 450 - 850

            :param int operation: Method of quantification 0 -2/
                              0 = subtraction
                              1 = division
                              2 = peak

            :param str expected_error: Expected error message

            :param int start_position: Narrower start position 0 - 5000

            :param int stop_position: Narrower end position 0 - 5000

            :param int offset: Offset value

            :param int ignore_dry_scan: 0, or 1 for ignoring the dry scan

            :return: Command String/ bool True if error condition is found.

        """

        expected_error = str(expected_error)
        self.logging.info('expected error is: {}: '.format(expected_error))

        cmd = application.quantify_optical_signal(assay_channel, wavelength_band_index, start_of_band,
                                                  end_of_band, operation, start_position, stop_position, offset,
                                                  ignore_dry_scan)

        output = self.wait_for_serial_output(
            wait_for_value=expected_error,
            wrapped_command=cmd,
            test_step=False,
            timeout=25
        )

        if not output:
            return False

        return output

    def quantify_optical_signal_np_specific_error(self, assay_channel, wavelength_band_index, number_of_pixels,
                                                  nominal_wavelength, expected_error, offset=0, tolerance=5,
                                                  ignoredryscan=False):
        """QOS API command is used to quantify the optical signal of a spectrum, generated by
            a fluorescence and a background measurement of the same type and producing a single
            value for each wavelength of interest.

            :param int assay_channel: The channel data to be analysed 0-3

            :param int wavelength_band_index: Index for band of interest to store signal optical values 0-1

            :param int number_of_pixels: Number of pixels to average on either side

            :param int nominal_wavelength: The peak pixel found by the code should be +/-
                                       of the nominal wavelength

            :param str expected_error: Expected message from command

            :param int offset: offset from the nominal wavelength (optional parameter)
            
            :param int tolerance: tolerance in nm around the nominal wavelength (optional parameter)

            :param int ignoredryscan: 0, or 1 to ignore the dry scan

            :return: Command String/ bool True if error condition is found.

        """
        expected_error = str(expected_error)
        self.logging.info('expected error is: {}: '.format(expected_error))

        if ignoredryscan:
            ignoredryscan = IGNORE_DRY_SCAN
        else:
            ignoredryscan = USE_DRY_SCAN

        cmd = application.quantify_optical_signal_np(
            assay_channel, wavelength_band_index, number_of_pixels, nominal_wavelength, offset, tolerance,
            ignoredryscan)

        output = self.wait_for_serial_output(
            wait_for_value=expected_error,
            wrapped_command=cmd,
            test_step=False,
            timeout=25
        )

        if not output:
            return False

        return output

    def quantify_optical_signal_np(self, assay_channel, wavelength_band_index, number_of_pixels, nominal_wavelength,
                                   offset=0, tolerance=5, ignoredryscan=False):
        """QOS API command is used to quantify the optical signal of a spectrum, generated by
            a fluorescence and a background measurement of the same type and producing a single
            value for each wavelength of interest.

            :param int assay_channel: The channel data to be analysed 0-3

            :param int wavelength_band_index: Index for band of interest to store signal optical values 0-1

            :param int number_of_pixels: Number of pixels to average on either side

            :param int nominal_wavelength: The peak pixel found by the code should be +/-
                                       of the nominal wavelength
                                       
            :param int offset: offset from the nominal wavelength (optional parameter)
            
            :param int tolerance: tolerance in nm around the nominal wavelength (optional parameter)

            :param bool ignoredryscan: just use the wet scan results without subtracting dry (optional parameter)


            :return: Command String/ bool False if error condition is found.

        """

        if ignoredryscan:
            ignoredryscan = IGNORE_DRY_SCAN
        else:
            ignoredryscan = USE_DRY_SCAN

        cmd = application.quantify_optical_signal_np(
            assay_channel, wavelength_band_index, number_of_pixels, nominal_wavelength, offset, tolerance,
            ignoredryscan)

        wait_string = QOSNP_OK_MESSAGE
        output = self.wait_for_serial_output(
            wait_string,
            wrapped_command=cmd,
            test_step=False,
            timeout=25,
            error_condition=ERROR_QOSNP_COMMAND
        )

        if not output:
            return False

        return output

    def optical_signal_correct(self, channel, fluoro_corr_index, wavelength_band, offset=None):
        """This command is used to set the specific fluorophore correction values stored in the MCU EEPROM.

            :param int channel: The channel to be updated 1 - 4

            :param int fluoro_corr_index: The correction factor to apply 1 -5

            :param int wavelength_band: Yellow-Green/Red/additional_1 0-3

            :param int offset: Offset to apply to signal following fluorophore correction

            :return: Output / bool False if error condition is found.

        """

        cmd = application.optical_signal_correct(channel, fluoro_corr_index, wavelength_band, offset)

        wait_string = OPTICAL_SIGNAL_CORRECT_OK_MESSAGE
        output = self.wait_for_serial_output(
            wait_string,
            wrapped_command=cmd,
            test_step=False,
            timeout=25,
            error_condition=ERROR
        )

        return output

    def delay(self, delay_time=2000):
        """ DELAY API command is used to implement a wait stage during a script.
            :param int delay_time: time to delay for.

        """

        cmd = application.delay_uut(delay_time)

        wait_string = DELAY_INDICATOR
        output = self.wait_for_serial_output(
            wait_string,
            wrapped_command=cmd,
            test_step=False,
            timeout=25
        )

        return output

    def calculate_average_of_signal(self, channel_bitfield, output_channel_idx, waveband_idx, var_limit=None):
        """ AOS API command is used to calculate the average of several optical signals.
            :param int channel_bitfield: channels to include in averaging

            :param int output_channel_idx: channel to write the result of the averaging to.

            :param int waveband_idx: waveband to carry out the averaging over.

            :param float var_limit: variation limit in percentage.

            :return: console output

        """

        cmd = application.calculate_aos(channel_bitfield, output_channel_idx, waveband_idx, var_limit)

        wait_string = OK_STATUS
        output = self.wait_for_serial_output(
            wait_string,
            wrapped_command=cmd,
            test_step=False,
            timeout=25,
            error_condition=ERROR_AOS_BEYOND_ALLOWED_VARIATION_LIMIT
        )

        return output

    def calculate_average_of_signal_error_aos(self, channel_bitfield, output_channel_idx, waveband_idx, var_limit=None):
        """ AOS API command is used to calculate the average of several optical signals.
            :param int channel_bitfield: channels to include in averaging

            :param int output_channel_idx: channel to write the result of the averaging to.

            :param int waveband_idx: waveband to carry out the averaging over.

            :param float var_limit: variation limit in percentage.

            :return: console output

        """

        cmd = application.calculate_aos(channel_bitfield, output_channel_idx, waveband_idx, var_limit)

        wait_string = OK_STATUS
        output = self.wait_for_serial_output(
            wait_string,
            wrapped_command=cmd,
            test_step=False,
            timeout=25,
            error_condition=ERROR_AOS_INVALID_QOS_VALUE
        )

        return output

    def fluorophore_check(self, a_channel, start_wavelength, end_wavelength,
                          min_threshold, max_threshold, start_pos, end_pos):
        """FLUOROPHORE_CHECK API command performs a fluorophore threshold check on a specified
            channels dry measurement.

            :param int a_channel: Channel to perform check on

            :param int start_wavelength: start of wavelength band

            :param int end_wavelength: end of wavelength band

            :param float min_threshold: minimum threshold

            :param float max_threshold: maximum threshold

            :param int start_pos: channel start

            :param int end_pos: channel end

            :return: Command String

        """

        cmd = application.fluorophore_check(a_channel, start_wavelength, end_wavelength,
                                            min_threshold, max_threshold, start_pos, end_pos)

        wait_string = ERROR_BAD_ARGS
        output = self.wait_for_serial_output(
            wait_string,
            wrapped_command=cmd,
            test_step=False,
            timeout=25
        )

        return output

    def fluid_mix(self, channels_mix, mix_lower_pos, mix_freq=0.3, timeout=200, num_of_cycles=10, mix_type=1,
                  mix_down_stroke_prop=0.5, open_loop_comp_factor=0.1, dac_offset='', dac_magnitude=''):
        """FMIX API command is used to mix the fluid front between two contacts in the fluid channel.

            :param int channels_mix: channel to mix

            :param int mix_lower_pos: mix low position

            :param float mix_freq: mixing frequency

            :param int timeout: timeout

            :param int num_of_cycles: number of mixing cycles

            :param int mix_type: mixing type

            :param float mix_down_stroke_prop: Mixing down stroke proportion

            :param float open_loop_comp_factor: open loop compensation factor

            :param int dac_offset: DAC offset

            :param int dac_magnitude: DAC Magnitude

            :return: Command String

        """

        cmd = application.fluid_mix(channels_mix, mix_lower_pos, mix_freq, timeout, num_of_cycles, mix_type,
                                    mix_down_stroke_prop, open_loop_comp_factor, dac_offset, dac_magnitude)

        wait_string = OK_STATUS
        output = self.wait_for_serial_output(
            wait_string,
            wrapped_command=cmd,
            test_step=False,
            timeout=25
        )

        return output

    def verify_adjusted_signal(self, optical_signal_list, correction_factor):
        signal_corrected = False

        for idx in range(len(optical_signal_list)):
            signal_corrected = False

            optical_signal_params = optical_signal_list[idx]
            optical_signal_uut = optical_signal_params["optical_signal"]
            corr_factor_uut = optical_signal_params["corr_factor"]
            corrected_result_uut = optical_signal_params["corrected_signal"]
            offset = optical_signal_params["offset"]

            if corr_factor_uut == correction_factor:
                calc_corrected_result = (float(optical_signal_uut) / float(corr_factor_uut)) + offset
                calc_difference = abs(calc_corrected_result - corrected_result_uut)

                self.logging.info('Corrected signal UUT {} and calculated corrected signal {}'
                                  .format(corrected_result_uut, calc_corrected_result))

                if calc_difference < TOLERANCE:
                    signal_corrected = True
            else:
                self.logging.error('Instrument not using correction factor from MCU EEPROM.')

        return signal_corrected

    def return_qos_calculations_params(self, output):
        dry = None
        wet = None
        int_time = None
        opt_signal = None

        output_lines = output.replace("\r", "").split("\n")

        qosnp_calculations_params = (r"wet: (-?\d+.\d*) dry: (-?\d+.\d*) method: (\d+) offset: (\d+.\d*) "
                                     r"intTime: (\d+.\d*)")
        qos_calculations_params = r"wet: (-?\d+.\d*) dry: (-?\d+.\d*) method: (\d+) intTime: (\d+.\d*)"
        qosnp_calculations_params_nodry = (r"wet: (-?\d+.\d*) dry: (IGNORED) method: (\d+) offset: (\d+.\d*) "
                                           r"intTime: (\d+.\d*)")
        qos_calculations_params_nodry = r"wet: (-?\d+.\d*) dry: (IGNORED) method: (\d+) intTime: (\d+.\d*)"

        offset = None

        for line in output_lines:
            if "IGNORED" in line:
                m = re.search(qosnp_calculations_params_nodry, line)
                n = re.search(qos_calculations_params_nodry, line)
                dry = "IGNORED"
                if m:
                    wet = float(m.group(1))
                    offset = float(m.group(4))
                    int_time = float(m.group(5))
                elif n:
                    wet = float(n.group(1))
                    int_time = float(n.group(4))
                else:
                    return False

            elif "method" in line:
                m = re.search(qosnp_calculations_params, line)
                n = re.search(qos_calculations_params, line)
                if m:
                    wet = float(m.group(1))
                    dry = float(m.group(2))
                    offset = float(m.group(4))
                    int_time = float(m.group(5))
                elif n:
                    wet = float(n.group(1))
                    dry = float(n.group(2))
                    int_time = float(n.group(4))
                else:
                    return False

            elif "Optical Signal" in line:
                opt_signal = line.split(":")[2].strip()
                opt_signal = float(opt_signal)
                self.logging.info(opt_signal)

        return dry, wet, int_time, offset, opt_signal

    @staticmethod
    def get_information_from_auditlog_file():

        auditlog_list = AuditLogList().get_list_of_results()
        auditlog_list.sort(reverse=True)
        latest_auditlog = auditlog_list[0]

        mes_file = AuditLogFile(AUDITLOG, latest_auditlog)

        return mes_file

    @staticmethod
    def get_hct_compensation_values(mes_file, assay_nr):

        comp_params_val = mes_file.get_assay_compensation_params(assay_nr)

        hct_percent_value = mes_file.hct_percent_value()

        return [comp_params_val, hct_percent_value]

    def get_response_time_for_dclose_timeout(self):

        self.wait_for_serial_output("DCLOSE 13;", timeout=16, test_step=True)

        time_1 = time.time()

        self.wait_for_serial_output(DOOR_CLOSE_TIMEOUT_ERROR, timeout=16, test_step=False)

        time_2 = time.time()

        time_difference = float(time_2) - float(time_1)

        return time_difference

    def get_response_time_for_sample_not_added(self):

        time_1 = time.time()

        self.wait_for_serial_output(UI_STRINGS.MODAL_ERROR_016_GUI,
                                    timeout=241,
                                    test_step=False)

        time_2 = time.time()

        time_difference = float(time_2) - float(time_1)

        return time_difference

    def get_response_time_for_fluid_command_timeout(self, wait_for):
        self.wait_for_serial_output(
            wait_for,
            timeout=240,
            test_step=True,
        )

        time_1 = time.time()

        self.wait_for_serial_output(
            ERROR_COMMAND_TIMEOUT,
            timeout=20,
            test_step=False,
        )

        time_2 = time.time()

        time_difference = float(time_2) - float(time_1)

        return time_difference

    def _turn_on_leds(self, value=LED_AS_WHITE_VALUE):
        for led in LED_PIN_RANGE:
            self.strip.write_pot(led, value)

    def _turn_off_leds(self, value=LED_AS_OFF_VALUE):
        for led in LED_PIN_RANGE:
            self.strip.write_pot(led, value)

    def _add_sample_immuno(self, wait_for_value=CLOSE_DOOR_INDICATOR, timeout=10):
        self.wait_for_serial_output(
            wait_for_value=wait_for_value,
            timeout=timeout,
            test_step=True,
            wrapped_command=self.strip.add_sample
        )

    def _move_fluid_channel_to_position(self, channel, position,
                                        wait_for=XMSG_COMMAND_COMPLETE,
                                        error_condition=FMOV_TIMEOUT,
                                        timeout=15):

        self._clear_bladder_down(channel - 1)
        self.strip.set_fluid_channel_and_position(channel, position)

        return self.wait_for_serial_output(wait_for,
                                           error_condition=error_condition,
                                           timeout=timeout,
                                           test_step=True)

    def _clear_fluid_in_all_channels_to_position(self, position):
        self.strip.clear_fluid_channel_and_position(1, position)
        self.strip.clear_fluid_channel_and_position(2, position)
        self.strip.clear_fluid_channel_and_position(3, position)
        self.strip.clear_fluid_channel_and_position(4, position)

    def _move_fluid_in_all_channels_to_position(self, position,
                                                wait_for=XMSG_COMMAND_COMPLETE,
                                                error_condition=FMOV_TIMEOUT,
                                                timeout=15):

        self._clear_bladder_down_all_channels(bladder_up_delay=0.0)
        BaseTestCase.last_serial_data = None

        self.strip.set_fluid_channel_and_position(1, position)
        self.strip.set_fluid_channel_and_position(2, position)
        self.strip.set_fluid_channel_and_position(3, position)
        self.strip.set_fluid_channel_and_position(4, position)

        if not wait_for:
            return None
        return self.wait_for_serial_output(wait_for,
                                           error_condition=error_condition,
                                           timeout=timeout,
                                           test_step=True)

    def _move_fluid_in_channels_to_position(self, channel, target_position,
                                            wait_for=FLUID_COMMAND_COMPLETE,
                                            error_condition=FMOV_TIMEOUT,
                                            timeout=15):

        BaseTestCase.last_serial_data = None

        self.strip.set_fluid_channel_and_position(channel=channel, position=target_position)

        return self.wait_for_serial_output(wait_for,
                                           error_condition=error_condition,
                                           timeout=timeout,
                                           test_step=True)

    def _simulate_fluid_mov_in_channels_to_target_a(self, wait_for_fmix=False):

        self.wait_for_serial_output(
            FMOV_ALL_BLADDERS_TARGET_TWO,
            timeout=120,
            test_step=True)

        # Short delay before sending fluid movement signal
        self.sleep(FLUID_MOVEMENT_WAIT)

        # Simulate movement to target position two - Fluid is at first contact.
        self._move_fluid_in_all_channels_to_position(FLUID_POSITION_2)

        if wait_for_fmix:
            self.wait_for_serial_output(
                FMIX_COMMAND_INDICATOR,
                timeout=120,
                test_step=True)

    def _simulate_fluid_mov_in_channels_to_target_b(self, wait_for_fmix=False):

        self.wait_for_serial_output(
            FMOV_ALL_BLADDERS_TARGET_THREE,
            timeout=30,
            test_step=True)

        # Short delay before sending fluid movement signal
        self.sleep(FLUID_MOVEMENT_WAIT)

        # Simulate movement to target position two - Fluid is at first contact.
        self._move_fluid_in_all_channels_to_position(FLUID_POSITION_3)

        if wait_for_fmix:
            self.wait_for_serial_output(
                FMIX_COMMAND_INDICATOR,
                timeout=120,
                test_step=True)

    def _simulate_fluid_mov_in_channel_to_position(self, channel, target_position, wait_for_value):

        self.wait_for_serial_output(
            wait_for_value=wait_for_value,
            timeout=30,
            test_step=True)

        # Short delay before sending fluid movement signal
        self.sleep(FLUID_MOVEMENT_WAIT)

        # Simulate movement to target position
        self._move_fluid_in_channels_to_position(channel=channel, target_position=target_position)

    def _simulate_fluid_return_for_all_channels(self, wait_for='RSP:{TYPE:FWAIT'):

        self._clear_fluid_in_all_channels_to_position(FLUID_POSITION_3)

        self.sleep(MINIMAL_PAUSE)

        self._clear_fluid_in_all_channels_to_position(FLUID_POSITION_2)

        self.wait_for_serial_output(wait_for_value=wait_for,
                                    timeout=120,
                                    test_step=True)

    def _simulate_bladder_movements(self):
        self.simulate_strip_movements_until_log_event(PVREL_INDICATOR,
                                                      90, test_step=True)

    def self_check_before_immuno(self):
        self._simulate_bladder_movements()

        # wait for heating complete
        self._wait_for_heating_complete()

        self._wait_for_head_homed_ack()

        self._turn_off_leds()

        self._wait_for_add_sample_indication()

    def _set_ohct_filter_for_wet_scan(self, ohct_filter):

        if ohct_filter in range(1, 5):
            self.logging.info('ohct_filter in valid range')
            position = ohct_filter
            set_OHCT_position(1)
            set_OHCT_position(position)
        else:
            self.logging.info('ohct_filter not in valid range')

    def _perform_wet_ohct_measurements(self, ohct_filter):
        self.wait_for_serial_output(OHCTMOV_COMMAND_ACCEPTED,
                                    timeout=90)

        self._set_ohct_filter_for_wet_scan(ohct_filter)

    def _return_calculated_assay_calibration(self, assay_params, assay_nr):

        cal_curve_values = assay_params[0]
        raw_signal_value = assay_params[1]

        calibrated_value_test = self.TQOSC.calculate_calibrated_value(
            cal_curve_values, raw_signal_value, assay_nr)

        return calibrated_value_test

    @staticmethod
    def _get_optical_signal_params(output):
        """
        This function extracts the values from the response of OPTICAL_SIGNAL_CORRECT API command and return a list

        for SW version 1.23 and before:
        RSP:{TYPE:OPTICAL_SIGNAL_CORRECT, STATUS:OK_STATUS, PAYLOAD:{Previous 121293.968334,
            Corr 1.015088,
            updated 119491.086816}}

        for SW version 1.24 onwards:
        RSP:{TYPE:OPTICAL_SIGNAL_CORRECT, STATUS:OK_STATUS, PAYLOAD:{Previous 121293.968334,
            Correction 1.015088,
            Offset 0.000000,
            Updated 119491.086816}}

        """

        optical_correction_params = (r"Previous (?P<previous>-?\d+.\d*), Corr(?:ection)? (?P<corr>-?\d+.\d*), "
                                     r"(?:Offset (?P<offset>-?\d+.\d*), )?[u|U]pdated (?P<updated>-?\d+.\d*)")
        optical_signal_list = []

        output_lines = output.replace("\r", "").split("\n")

        for line in output_lines:
            if "TYPE:OPTICAL_SIGNAL_CORRECT, STATUS:OK_STATUS" in line:
                m = re.search(optical_correction_params, line)
                if m:
                    optical_signal = float(m.group('previous'))
                    corr_factor = float(m.group('corr'))
                    offset = float(m.group('offset'))
                    corrected_signal = float(m.group('updated'))
                    result = {"optical_signal": optical_signal, "corr_factor": corr_factor, "offset": offset,
                              "corrected_signal": corrected_signal}
                    optical_signal_list.append(result)

        return optical_signal_list

    @staticmethod
    def calculate_average_of_signals(calibrated_signals, assay_list):
        calibrated_signal_list = []
        num_of_channels = len(assay_list)

        for val in assay_list:
            calibrated_result = calibrated_signals[val]
            calibrated_signal_list.append(calibrated_result)

        average_of_assay = sum(calibrated_signal_list) / num_of_channels

        return average_of_assay, calibrated_signal_list

    @staticmethod
    def _get_hct_calibration_values(mes_file, assay_nr):

        cal_curve_val = mes_file.get_assay_LUT(assay_nr, FINGER_STICK_BLOOD)

        hct_percent_raw_value = mes_file.hct_percent_raw_value()

        hct_percent_value = mes_file.hct_percent_value()

        return [cal_curve_val, hct_percent_raw_value, hct_percent_value]

    @staticmethod
    def _get_assay_calibration_values(mes_file, assay_nr, sample_type=FINGER_STICK_BLOOD):

        cal_curve_val = mes_file.get_assay_LUT(assay_nr, sample_type)

        raw_optical_signal = mes_file.raw_optical_signal_value(assay_nr)

        optical_signal = mes_file.optical_signal_value(assay_nr)

        return [cal_curve_val, raw_optical_signal, optical_signal]

    def _get_cal_information_from_auditlog_file(self, num_of_assays, sample_type, hct_assay=False):
        """ Get list of auditlog files and use the latest one.
            :return: assay LUT parameters
        """

        auditlog_list = AuditLogList().get_list_of_results()
        auditlog_list.sort(reverse=True)
        latest_auditlog = auditlog_list[0]

        mes_file = AuditLogFile(AUDITLOG, latest_auditlog)

        assay_params = []

        if hct_assay:
            assay_params.append(self._get_hct_calibration_values(mes_file=mes_file, assay_nr=1))

            for x in range(2, num_of_assays + 1):
                assay_params.append(self._get_assay_calibration_values(mes_file=mes_file,
                                                                       assay_nr=x,
                                                                       sample_type=sample_type))
        else:
            for x in range(1, num_of_assays + 1):
                assay_params.append(self._get_assay_calibration_values(mes_file=mes_file,
                                                                       assay_nr=x,
                                                                       sample_type=sample_type))

        return assay_params

    def compare_calculated_assay_calibration(self, assay_params, assay_nr):

        cal_curve_values = assay_params[0]
        raw_signal_value = assay_params[1]
        calibrated_signal_value = assay_params[2]

        calibration_correct = self.TQOSC.compare_calculated_calibrated_value(
            cal_curve_values, raw_signal_value, calibrated_signal_value, assay_nr)

        return calibration_correct

    def _get_thresh_params(self, output):
        calc_ass_diff_limit = []
        range_sensitivity_avg = []
        high_sensitivity_avg = []

        output_lines = output.replace("\r", "").split("\n")

        for line in output_lines:
            if 'Calculated assay difference limit' in line:
                val = line.split(': ')
                val = float(val[2])
                calc_ass_diff_limit.append(val)
            if 'Range Sensitivity' in line:
                val = line.split(': ')
                val = float(val[2])
                range_sensitivity_avg.append(val)
            if 'High Sensitivity' in line:
                val = line.split(': ')
                val = float(val[2])
                high_sensitivity_avg.append(val)

        thresh_val_list = [calc_ass_diff_limit, range_sensitivity_avg, high_sensitivity_avg]
        self.logging.info(thresh_val_list)

        return thresh_val_list

    def qc_setup_no_fluid_move(self,
                               log_in=True,
                               home_screen=True,
                               scan_lot_file=True,
                               lot_number=QC_LOW_LOT_NUMBER_DDIMER_SCHEME1):

        if log_in:
            self.do_login_user()

        if home_screen:
            self._select_qc_test_from_home_screen()

        self._open_door_and_insert_strip(scan_lot_file=scan_lot_file)

        self._turn_on_leds()

        self._select_qc_level_and_qc_lot_number(lot_number=lot_number)

        self.self_check_before_immuno()

        self._add_sample_immuno()

        self._close_the_door()

    @nottest
    def verify_final_test_result(self, final_result_test, final_result_uut):

        final_result_test = round(final_result_test, 1)

        self.logging.info('Final result from test: {} and from uut: {}'
                          .format(final_result_test, final_result_uut))

        final_result_diff = abs(final_result_test - final_result_uut)

        return final_result_diff < TOLERANCE

    def verify_sample_type_in_tr(self, sample_type_expected):
        """ Print the latest test result for this run.
        """

        tr_list = TestResultList().get_list_of_results()
        tr_list.sort(reverse=True)
        test_result_set = tr_list[0]

        tr_file = TestResultFile(test_result_set)

        sample_type = tr_file.sample_type

        self.logging.info('Sample type is: {} and expected is: {}'.format(sample_type, sample_type_expected))

        return sample_type == sample_type_expected

    @staticmethod
    def reconstruct_qc_lot_number_result_summary():

        tr_list = TestResultList().get_list_of_results()
        tr_list.sort(reverse=True)
        test_result_set = tr_list[0]

        tr_file = TestResultFile(test_result_set)

        reconstructed_qc_lot_number = '100' + str(tr_file.control_liquid_lot_number) + '000' + \
                                      str(tr_file.tst_type_number) + str(tr_file.control_level_number)

        return reconstructed_qc_lot_number

    @staticmethod
    def _get_test_purpose_result_summary():

        tr_list = TestResultList().get_list_of_results()
        tr_list.sort(reverse=True)
        test_result_set = tr_list[0]

        tr_file = TestResultFile(test_result_set)

        return tr_file.tst_purpose

    def _simulate_fluid_mov_in_all_channels_to_target(self, fmov_target, fluid_position):

        self.wait_for_serial_output(
            wait_for_value=fmov_target,
            timeout=50,
            test_step=True)

        # Short delay before sending fluid movement signal
        self.sleep(FLUID_MOVEMENT_WAIT)

        # Simulate movement to target position - Fluid is at the specified contact.
        self._move_fluid_in_all_channels_to_position(position=fluid_position)

    def _wait_for_fmix_indicator(self):

        self.wait_for_serial_output(
            FMIX_COMMAND_INDICATOR,
            timeout=120,
            test_step=True)

    @staticmethod
    def get_qualitative_results_from_tr(block_number):
        """
        Extract the qualitative result and corresponding assay name from result blocks for the block number passed.
        """

        tr_list = TestResultList().get_list_of_results()
        tr_list.sort(reverse=True)
        test_result_set = tr_list[0]

        tr_file = TestResultFile(test_result_set)

        assay_name = tr_file.result_x_assay_name(block_number=block_number)
        result = tr_file.result_x_qualitative_result_text(block_number=block_number)

        return assay_name, result

    def get_quant_thresh_block_values_from_lotfile(self, result_index):
        """Open lot file and read out thresholding high parameters.
        """
        lf = LotFileFromDevice()
        lf.read_lot_file(wrapped_command="file lfopen {}".format(LOT_FILE))
        quant_thresh_block_values = lf.get_quant_result_thresh_block_values(result_index=result_index)

        self.logging.info('Thresholding Block values for result index {}: {}'.format(result_index,
                                                                                     quant_thresh_block_values))

        return quant_thresh_block_values

    def catch_high_sensitivity_maximum_difference_error(self):

        test_complete_with_error = self.wait_for_serial_output(ERROR_THRESHOLD_HIGH_SENSITIVITY_MAX_DIFF_EXCEEDED,
                                                               timeout=60,
                                                               test_step=False)

        set_OHCT_position(1)
        self._turn_off_sample_leds()

        return test_complete_with_error

    def catch_range_maximum_difference_error(self):

        test_complete_with_error = self.wait_for_serial_output(ERROR_THRESHOLD_RANGE_SENSITIVITY_MAX_DIFF_EXCEEDED,
                                                               timeout=60,
                                                               test_step=False)

        set_OHCT_position(1)
        self._turn_off_sample_leds()

        return test_complete_with_error

    def catch_thresh_maximum_difference_exceeded_error(self, log=""):
        if ERROR_THRESHOLD_MAX_DIFF_EXCEEDED in log:
            test_complete_with_error = log
        else:
            test_complete_with_error = (
                self.wait_for_serial_output(ERROR_THRESHOLD_MAX_DIFF_EXCEEDED,
                                            timeout=60,
                                            test_step=False))

        set_OHCT_position(1)
        self._turn_off_sample_leds()

        return test_complete_with_error

    @staticmethod
    def set_selftest_optical_bias():
        cmd = 'INS SPECTRO_SELFTEST_OPTICALBIAS_SET ' + SPECTROMETER_OPTICAL_BIAS
        BaseTestCase.wait_for_serial_output(OK_STATUS,
                                            wrapped_command=cmd,
                                            test_step=True)

    def get_spdg_raw_output(self, channel, wet_or_dry, data_type=SPATIAL_SCAN):
        """
        Get output from SPDG as string
        @param channel: int: channel to get
        @param wet_or_dry: int: 1 for wet, 0 for dry
        @param data_type: type of scan data, default SPATIAL_SCAN
        @return: str: log
        """
        wait_for = SPECTRO_COMMAND_COMPLETE
        command = application.get_scan_data(data_type, channel, wet_or_dry)
        raw_spectra_data = str(self.wait_for_serial_output(wait_for, timeout=50,
                                                           test_step=False, wrapped_command=command, verbose=False))
        return raw_spectra_data

    @staticmethod
    def find_closest_wavelength(lst, target):
        return min(lst, key=lambda x: abs(x - target))

    @staticmethod
    def get_spdg_wavelengths(log):
        """
        Extract the wavelengths from an SPDG log
        @param log: str: scan log
        @return: list of floats: wavelengths
        """
        match = re.search(REGEXP_WAVELENGTHS, log)
        assert match, "Could not find wavelengths in SPDG log"
        return [float(x) for x in match.group(1).split(', ')]

    @staticmethod
    def get_spdg_data(log, integration_time=50):
        """
        Extract the scan data from an SPDG log
        @param log: str: scan log
        @param integration_time: int: integration time to get data for.
                                      Defaults are 50, 25, 5 for scan indices 0-2 respectively.
        @return: numpy array of scan data
        """
        matches = re.findall(REGEXP_PIXEL_DATA, log)
        assert matches, "Could not find pixel data in SPDG log"
        spdg_data = []
        for int_time, data in matches:
            if int(int_time) == integration_time * 1000:  # spdg output shows provided int time * 1000
                spdg_data.append([float(x) for x in data.split(', ')])
        # The data as logged by SPDG is a row per position. We need a row by wavelength, so we transpose the data
        # NB The spreadsheet generated by MeterAPI does this same transposition
        return numpy.array(spdg_data).transpose()

    def get_spdg_dict(self, log, integration_time=50):
        """
        Extract a dictionary of wavelength: [data] from SPDG log
        @param log: str: scan log
        @param integration_time: int: integration time to get data for.
                                      Defaults are 50, 25, 5 for scan indices 0-2 respectively.
        @return: dict: wavelength: [data_list]
        """
        wavelengths = self.get_spdg_wavelengths(log)
        spdg_data = self.get_spdg_data(log, integration_time)
        return {w: list(d) for w, d in zip(wavelengths, spdg_data)}

    def get_spdg_for_wavelength(self, wavelength, channel=0, wet_or_dry=0, integration_time=50):
        """
        Give a wavelength, channel and wet/dry, return list of data across positions
        @param wavelength: the wavelength (nearest match) to get the data for
        @param channel: channel to use (default 0)
        @param wet_or_dry: int: 1 for wet, 0 for dry (default dry)
        @param integration_time: int: integration time to get data for.
                                      Defaults are 50, 25, 5 for scan indices 0-2 respectively.
        @return: list of float: data points
        """
        log = self.get_spdg_raw_output(channel, wet_or_dry)
        spdg_dict = self.get_spdg_dict(log, integration_time)
        actual_wavelength = self.find_closest_wavelength(list(spdg_dict.keys()), wavelength)
        data = spdg_dict[actual_wavelength]
        return data

    def _simulate_fluid_mov_in_all_channels_to_target_a(self):

        self.wait_for_serial_output(
            FMOV_ALL_BLADDERS_TARGET_TWO,
            timeout=240,
            test_step=True)

        # Short delay before sending fluid movement signal
        self.sleep(FLUID_MOVEMENT_WAIT)

        # Simulate movement to target position three - Fluid is at first contact.
        self._move_fluid_in_all_channels_to_position(FLUID_POSITION_2)

        self.wait_for_serial_output(
            FMIX_COMMAND_INDICATOR,
            timeout=120,
            test_step=True)

    def _simulate_fluid_mov_in_all_channels_to_target_b(self):

        self.wait_for_serial_output(
            FMOV_ALL_BLADDERS_TARGET_THREE,
            timeout=240,
            test_step=True)

        # Short delay before sending fluid movement signal
        self.sleep(FLUID_MOVEMENT_WAIT)

        # Simulate movement to target position three - Fluid is at second contact.
        self._move_fluid_in_all_channels_to_position(FLUID_POSITION_3, timeout=30)

        self.wait_for_serial_output(
            FMIX_COMMAND_INDICATOR,
            timeout=120,
            test_step=True)

    def _simulate_fluid_mov_in_all_channels_to_target_c(self):

        self.wait_for_serial_output(
            FMOV_ALL_BLADDERS_TARGET_FOUR,
            timeout=240,
            test_step=True)

        # Short delay before sending fluid movement signal
        self.sleep(FLUID_MOVEMENT_WAIT)

        # Simulate movement to target position four - Fluid is at third contact.
        self._move_fluid_in_all_channels_to_position(FLUID_POSITION_4)

        self.wait_for_serial_output(
            FMIX_COMMAND_INDICATOR,
            timeout=120,
            test_step=True)

    def _turn_on_covid_sample_leds(self, value_0=LED_AS_COVID_WHITE_VALUE_0, value_1=LED_AS_COVID_WHITE_VALUE_1,
                                   value_2=LED_AS_COVID_WHITE_VALUE_2, value_3=LED_AS_COVID_WHITE_VALUE_3):
        # LEDs for channels 1, 2 and 3 as channel 0 is control solution.
        self._turn_on_sample_leds(value_0=value_0, value_1=value_1, value_2=value_2, value_3=value_3)

    def _turn_on_low_covid_sample_leds(self, value_0=LED_AS_COVID_WHITE_VALUE_0, value_1=LED_AS_COVID_LOW_WHITE_VALUE_1,
                                       value_2=LED_AS_COVID_LOW_WHITE_VALUE_2, value_3=LED_AS_COVID_LOW_WHITE_VALUE_3):
        # LEDs for channels 1, 2 and 3 as channel 0 is control solution.
        self._turn_on_sample_leds(value_0=value_0, value_1=value_1, value_2=value_2, value_3=value_3)

    def _turn_on_varying_intensity_covid_sample_leds(self, led_varying_intensity):
        # LEDs for channels 1, 2 and 3 as channel 0 is control solution.
        led_varying_intensity.reverse()
        for idx, led in enumerate(LED_PIN_RANGE):
            self.strip.write_pot(led, led_varying_intensity[idx])
