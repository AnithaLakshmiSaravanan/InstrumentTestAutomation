'''
Created on 14 Aug 2017

Human-readable interface to commands called by tests

Ref: S-RD-DOUT-00224 Instrument Embedded Application APIs
'''

from __future__ import absolute_import
from __future__ import print_function
import inspect
import re

from framework.test.nottest import nottest


from framework.config.system import CONFIG
from framework.comms import threaded_serial_comms
from framework.application.touch_ui import get_touch_center_command
from framework.page_objects import keyboard


SERIAL = threaded_serial_comms

# HELPERS


def __require_earlier_params(param_list):
    '''
        this is a private function which uses inspect to get the calling function
        and the values of the parameters given. The parameters names are provided in
        the correct order in param_list, and are inspected in reverse order.
        
        If a later parameter is not None, all earlier parameters must also be 'not None'
        or an assertion will be raised
    '''
    fn = inspect.currentframe().f_back.f_code.co_name
    lcl = inspect.currentframe().f_back.f_locals
    
    wrong_type_message = "application::__require_earlier_params: param_list supplied is an incorrect type : {}".format(type(param_list))
    assert isinstance(param_list, list) or isinstance(param_list, tuple), wrong_type_message
    assert len(param_list) > 1, "application::__require_earlier_params: param_list supplied is too short"
        
    param_list.reverse()
    for idx in range(1, len(param_list)):
        p2 = param_list[idx-1]
        p1 = param_list[idx]
        
        if lcl[p2] is not None:
            msg = "application.{}: If {} is supplied, {} is a required parameter".format(fn, p2, p1)
            assert lcl[p1] is not None, msg
    
def __ensure_local_value(value, to_string=r"{}"):
    return "" if value is None else to_string.format(value)

def format_sd_card():
    '''SD card format helper method

    :return: Command String

    '''
    command = 'file format'
    return command


def file_dir(directory=None):
    '''Command interface for file dir

        returns a list of directories(default)

        or the contents of a directory if supplied

        :param directory: directory name

        :return: Command String

    '''

    if directory is None:
        command = 'file dir'
    else:
        command = 'file dir {}'.format(directory)

    return command

# FILE


def file_trsave():
    '''Serial command interface for tr save

        :return: Command String

    '''
    command = 'tr save'
    return command


def show_results(result_num):
    '''Serial command interface for tr show

        :return: Command String

    '''
    return 'tr show {}'.format(result_num)


def crc_file(file_name):
    '''Serial command interface for file CRC

        :param file_name: as address, file path and name

        :return: Command String

    '''
    command = 'file crc {}'.format(file_name)
    return command


def cat_file(file_name):
    '''Serial command interface for file CAT

        :param file_name: as address, file path and name

        :return: Command String

    '''
    command = 'file cat {}'.format(file_name)
    return command


def hash_file(file_name):
    '''Serial command interface for file hash

        :param file_name: as address, file path and name

        :return: Command String

    '''
    command = 'file hash {}'.format(file_name)
    return command


def delete_file(file_name):
    '''Serial command interface delete file

        :param file_name: as address, file path and name

        :return: Command String

    '''
    command = 'file del {}'.format(file_name)
    return command

def copy_file(filename, new_filename):
    """
    Copy a file with 'filename'.  The copied file will be named new_filename
    @param filename: str: the full name of the file to copy including extension. E.g. 6001000.LCF
    @param new_filename: str: the full name of the copied file including extension. E.g. 6001001.LCF
    @return: command as a string with parameters
    """
    return "FILE COPY {!s} {!s}".format(filename, new_filename)


# HARDWARE

def text_Entry(type_input, start_upper=True):
    return keyboard.collate_touch_commands(type_input, start_upper=start_upper)


def _get_version():
    '''Serial command framework interface for Version

        :return: Command String

        .. note:: This may require some parsing of output

    '''
    cmd = CONFIG.get('HARDWARE', 'VERSION')
    command = 'INS {}'.format(cmd)
    return command


def get_switch_limit_statuses():
    '''Serial command interface for LIM

        :return: Command String

    '''
    cmd = CONFIG.get('GENERAL', 'LIM')
    command = 'INS {}'.format(cmd)
    return command


def get_uut_time():
    '''Serial command interface for TIME


        :return: Command String

    '''
    cmd = CONFIG.get('GENERAL', 'TIME')
    command = 'INS {}'.format(cmd)
    return command


def read_write_cpld(address, value=None):
    '''Serial command interface for write CPLD


        :param str address: range 0x00 - 0x7F

        :param str value: range 0x0000 - 0xFFFF

        :return: Command String

    '''
    cmd = CONFIG.get('HARDWARE', 'CPLD')

    if not value is None:
        # call without value
        command = 'INS {} {}'.format(cmd, address)
    else:
        # call with value
        command = 'INS {} {} {}'.format(cmd, address, value)

    return command


def cpld_self_test(itterations):
    '''Serial command interface for write CPLDST


        :param int itterations: number of test cycles

        :return: Command String

    '''
    cmd = CONFIG.get('HARDWARE', 'CPLDST')
    command = 'INS {} {!s}'.format(cmd, itterations)
    return command


def motor_debug_print():
    '''Serial command interface for write MOT

        :return: Command String

    '''
    cmd = CONFIG.get('HARDWARE', 'MOT')
    command = 'INS {}'.format(cmd)
    return command


def write_raw_value_to_cpld(write_val):
    '''Serial command interface for write SPI


        :param str write_val: The value to write to the register

        :return: Command String

    '''
    cmd = CONFIG.get('HARDWARE', 'SPI1')
    command = 'INS {} {}'.format(cmd, write_val)
    return command


def intitialise_time(year, month, day, hour, minute, second):
    '''initialise time after power up and before any patient test

            :param int year:

            :param int month:

            :param int day:

            :param int hour:

            :param int minute:

            :param int second:

            :return: Command String

    '''
    cmd = CONFIG.get('HARDWARE', 'TIME')
    command = 'INS {!s} {!s} {!s} {!s} {!s} {!s} {!s}'.format(
        cmd, year, month, day, hour, minute, second)
    return command

# General


def get_uut_commands_list():
    '''Serial command interface for LIST

        :return: Command String

    '''
    cmd = CONFIG.get('GENERAL', 'LIST')
    command = 'INS {}'.format(cmd)
    return command


def halt_uut():
    '''Serial command interface for HALT

        :return: Command String

    '''
    cmd = CONFIG.get('GENERAL', 'HALT')
    command = 'INS {}'.format(cmd)
    return command


def get_version():
    '''Serial command interface for HALT

        :return: Command String

    '''
    cmd = CONFIG.get('HARDWARE', 'VERSION')
    command = 'INS {}'.format(cmd)
    return command


def delay_uut(delay_time):
    '''Serial command interface for DELAY

        :param int delay_time: Time, in ms to wait for

        :return: Command String

    '''
    cmd = CONFIG.get('GENERAL', 'DELAY')
    command = 'INS {} {!s}'.format(cmd, delay_time)
    return command


def reset_channel_positions():
    '''Serial command interface for RCP

        :return: Command String

    '''
    cmd = CONFIG.get('GENERAL', 'RCP')
    command = 'INS {}'.format(cmd)
    return command


def set_sample_type(sample_type):
    '''Serial command interface for STYPE


       :param int sample_type: The sample type to expect

       :return: Command String

    '''
    cmd = CONFIG.get('GENERAL', 'STYPE')
    command = 'INS {} {!s}'.format(cmd, sample_type)
    return command


def set_strip_config(config):
    '''Serial command interface for SCONFIG


        :param int config: set config

        :return: Command String

    '''
    cmd = CONFIG.get('GENERAL', 'SCONFIG')
    command = 'INS {} {!s}'.format(cmd, config)
    return command

#::TODO: Review these
# def wait_for_door_open():
#     '''Serial command interface for DOPEN
#
#         :return: Command String
#
#     '''
#     cmd = CONFIG.get('GENERAL', 'DOPEN')
#     command = 'INS {}'.format(cmd)
#     return command
#
#
# def wait_for_door_close():
#     '''Serial command interface for DCLOSE
#
#         :return: console output
#
#     '''
#     cmd = CONFIG.get('GENERAL', 'DCLOSE')
#     command = 'INS {}'.format(cmd)
#     return command
#
#
# def wait_for_strip_insertion():
#     '''Serial command interface for STRIPIN
#
#         :return: console output
#
#     '''
#     cmd = CONFIG.get('GENERAL', 'STRIPIN')
#     command = 'INS {}'.format(cmd)
#     return command
#
# def wait_for_strip_removal():
#     '''Serial command interface for STRIPOUT
#
#          :return: console output
#
#     '''
#     cmd = CONFIG.get('GENERAL', 'STRIPOUT')
#     command = 'INS {}'.format(cmd)
#     return command
#
# def wait_for_initial_fill():
#     '''Serial command interface for FILL
#
#         :return: console output
#
#     '''
#     cmd = CONFIG.get('GENERAL', 'FILL')
#     command = 'INS {}'.format(cmd)
#     return command


# ASSAY

def calculate_assay_result(assayNum,
                           channelNum,
                           analysisType,
                           isBackgroundCorrected=True
                           ):
    '''Serial command interface for AYRESULT


        :param int assayNum: In a multi-part assay the assay to be analysed

        :param int channelNum: optical channel measurements were taken with

        :param int analysisType: method to analyse the assay result

        :param int isBackgroundCorrected: background correction

        :return: Command String

    '''
    cmd = CONFIG.get('GENERAL', 'FILL')
    command = 'INS {} {!s} {!s} {!s} {!s}'.format(
        cmd, assayNum, channelNum, analysisType, isBackgroundCorrected)
    return command


def channel_subtraction(channel_a, waveband_a, channel_b, waveband_b, channel_result, waveband_result,
                        slope_1=None, slope_2=None, intercept_1=None, intercept_2=None, fluoro_ratio_index=None):
    '''CHANNEL_SUBTRACTION API command is used to subtract one quantified optical signal (as produced by the QOS command) from another. 
        The API additionally provides slope and intercept parameters to apply linear correction to the values before and after the subtraction 
        is performed.  Slope and intercept parameters must all be specified or none. 

            :param int channel_a: Channel of minuend (item which is subtracted from)

            :param int waveband_a: Waveband of minuend (item which is subtracted from)
            
            :param int channel_b: Channel of subtrahend (item which is subtracted)

            :param int waveband_b: Waveband of subtrahend (item which is subtracted)

            :param int channel_result: Channel of where to store the result

            :param int waveband_result: Waveband of where to store the result
            
            :param float slope_1: Interpellation slope applied before subtraction 0-100.0

            :param float slope_2: Interpellation slope applied after subtraction 0-100.0

            :param float intercept_1: Interpellation intercept applied before subtraction 0-100000.0

            :param float intercept_2: Interpellation intercept applied after subtraction 0-100000.0
            
            :param int fluoro_ratio_index: Index from which the fluorophore correction ratio is read 1-5
            
            :return: Command String

    '''
    __require_earlier_params(["slope_1", "slope_2", "intercept_1", "intercept_2", "fluoro_ratio_index"])
    slope_1 = __ensure_local_value(slope_1)
    slope_2 = __ensure_local_value(slope_2)
    intercept_1 = __ensure_local_value(intercept_1)
    intercept_2 = __ensure_local_value(intercept_2)
    fluoro_ratio_index = __ensure_local_value(fluoro_ratio_index)
    

    cmd = CONFIG.get('ASSAY', 'CHANNEL_SUBTRACTION')
    command = 'INS {} {!s} {!s} {!s} {!s} {!s} {!s} {!s} {!s} {!s} {!s} {!s}'.format(
        cmd, channel_a, waveband_a, channel_b, waveband_b, channel_result, waveband_result,
        slope_1, slope_2, intercept_1, intercept_2, fluoro_ratio_index)
    
    return command.strip()


def quantify_optical_signal(e_channel, wavelength_band_index, start_of_band, end_of_band, operation,
                            start_pos=None, end_pos=None, offset=None, dry_scan_not_used=None,
                            truncate_low=None, truncate_high=None):
    '''Serial command interface for QOS

        :param int e_channel: The channel data to be analysed 0-3

        :param int wavelength_band_index: Index for band of interest to store signal optical values 0-1

        :param int start_of_band: Start wavelength of band 450-850

        :param int end_of_band: End wavelength of band 450 - 850

        :param int operation: Method of quantification 0 -2/
                              0 = PEAK
                              1 = SUBTRACTION
                              2 = DIVISION

        :param int start_pos: Narrower start position 0 - 5000

        :param int end_pos: Narrower end position 0 - 5000

        :param int dry_scan_not_used: 0 or 1

        :param int truncate_low: number of lowest values to be removed before averaging for each pixel

        :param int truncate_high: number of highest values to be removed before averaging for each pixel

        :return: Command String

    '''
    __require_earlier_params(["start_pos", "end_pos", "offset", "dry_scan_not_used", "truncate_low", "truncate_high"])
    start_pos = __ensure_local_value(start_pos)
    end_pos = __ensure_local_value(end_pos)
    offset = __ensure_local_value(offset)
    dry_scan_not_used = __ensure_local_value(dry_scan_not_used)
    truncate_low = __ensure_local_value(truncate_low)
    truncate_high = __ensure_local_value(truncate_high)
    
    cmd = CONFIG.get('ASSAY', 'QOS')
    
    command = 'INS {} {!s} {!s} {!s} {!s} {!s} {!s} {!s} {!s} {!s} {!s} {!s}'.format(
        cmd, e_channel, wavelength_band_index, start_of_band, end_of_band,
        operation, start_pos, end_pos, offset, dry_scan_not_used, truncate_low, truncate_high)
    return command.strip()


def quantify_optical_signal_np(assay_channel, wavelength_band_index, num_of_pixels, nominal_wavelength, offset, tolerance, ignoredryscan):
    '''Serial command interface for QOSNP

        :param int assay_channel: The channel data to be analysed 0-3

        :param int wavelength_band_index: Index for band of interest to store signal optical values 0-1

        :param int num_of_pixels: Number of pixels to average on either side

        :param int nominal_wavelength: The peak pixel found by the code should be +/-
                                       of the nominal wavelength

        :param int offset: offset from the nominal wavelength (optional parameter)
            
        :param int tolerance: tolerance in nm around the nominal wavelength (optional parameter)

        :param int ignoredryscan: do not subtract dry scan results from wet

        :return: Command String

    '''

    cmd = CONFIG.get('ASSAY', 'QOSNP')
    command = 'INS {} {!s} {!s} {!s} {!s} {!s} {!s} {!s}'.format(
        cmd, assay_channel, wavelength_band_index, num_of_pixels, nominal_wavelength, offset, tolerance, ignoredryscan)
    return command


def optical_signal_correct(channel, fluoro_corr_index, wavelength_band, offset=None):
    '''Serial command interface for OPTICAL_SIGNAL_CORRECT

        :param int channel: The channel data to be updated 1-4

        :param int fluoro_corr_index: The correction factor to apply

        :param int wavelength_band: 0 = Yellow/Green, 1 = Red

        :param int offset: Offset to apply to signal following fluorophore correction

        :return: Command String

    '''
    offset = __ensure_local_value(offset)
    
    cmd = CONFIG.get('SPECTRO', 'OPTICAL_SIGNAL_CORRECT')
    command = 'INS {} {!s} {!s} {!s} {!s}'.format(
        cmd, channel, fluoro_corr_index, wavelength_band, offset)
    return command.strip()


def calc_correction_factor(a_channel, correction_type, limit, waveband_index=0, red_ref_value=0, obc_channel=0, slope=0, intercept=0):
    '''Serial command interface for CALC_CORRECTION_FACTOR

        :param int a_channel: The channel data to be analysed 0-MAX_CHAN

        :param str type: Type of correction factor Red Fluoro, OBC, QC Plaque

        :param int limit: Percantage -inf-inf

        :param int waveband_index = Index for band of interest to store signal optical values 0-1

        :param int slope: -inf - inf

        :param int intercept: -inf - inf

        :param int red_ref_value: -inf - inf

        :param int obc_channel: Default 0

        :return: Command String

    '''

    cmd = CONFIG.get('ASSAY', 'CALC_CORRECTION_FACTOR')
    command = 'INS {} {!s} {!s} {!s} {!s} {!s} {!s} {!s} {!s}'.format(
        cmd, a_channel, correction_type, limit, waveband_index, red_ref_value, obc_channel, slope, intercept)
    return command


def set_inr_paramaters(pt_reference, isi):
    '''Set the calculation parameters used to convert a clot time to an INR value

        :param float pt_reference: Reference value of the INR calculation

        :param float isi: ISI (power) value for the INR calculation

        :return: Command String

    '''
    cmd = CONFIG.get('ASSAY', 'SET_PARAMS_INR')
    command = 'INS {} {!s} {!s}'.format(
        cmd, pt_reference, isi)
    return command


def get_inr_parameters():
    '''Get the calculation parameters used to convert a clot time to an INR value

        :return: Command String

    '''
    cmd = CONFIG.get('ASSAY', 'GET_PARAMS_INR')
    command = 'INS {}'.format(cmd)
    return command


def set_ohct_paramaters(kappa, hct_offset, dark_compensation_coefficient):
    '''Set the OHCT parameters

        :param float kappa: Slope of the HCT Calculation

        :param float hct_offset: Hct intercept value

        :param bool dark_compensation_coefficient: Enable / disable dark current compensation during the calculation

        :return: Command String

    '''
    cmd = CONFIG.get('ASSAY', 'SET_PARAMS_OHCT')
    command = 'INS {} {!s} {!s} {!s}'.format(
        cmd, kappa, hct_offset, dark_compensation_coefficient)
    return command


def get_ohct_parameters():
    '''Read the parameters used to determine that the clot time has occurred

        :return: Command String

    '''
    cmd = CONFIG.get('ASSAY', 'GET_PARAMS_OHCT')
    command = 'INS {}'.format(cmd)
    return command


def set_troponin_paramaters():
    '''SET_PARAMS_TROPONIN = SET_PARAMS_TROPONIN

        a_zero_response    a coefficient (zero response) value
        b_slope    b coefficient (slope)
        c_mid_concentration    c coefficient (mid concentration value)
        d_inf_response    d coefficient (infinite response value)
        g_asymmetry    g coefficient (asymmetry coefficient)
        number_hct_coefficients    number of HCT compensation coefficients to use
        hct_compensation_coeff[0]     hct Compensation intercept
        hct_compensation_coeff[1]    hct compensation slope

    .. todo:: NOT DOCUMENTED implement command interface'''
    return("set_troponin_paramaters NOT YET IMPLEMENTED ")


def get_troponint_parameters():
    '''GET_PARAMS_TROPONIN = GET_PARAMS_TROPONIN

    .. todo:: NOT DOCUMENTED implement command interface'''
    return("get_troponint_parameters NOT YET IMPLEMENTED ")


def set_ddimir_paramaters():
    '''SET_PARAMS_DDIMER = SET_PARAMS_DDIMER

    .. todo:: NOT DOCUMENTED implement command interface'''
    return("set_ddimir_paramaters NOT YET IMPLEMENTED ")


def get_ddimir_parameters():
    '''GET_PARAMS_DDIMER = GET_PARAMS_DDIMER

    .. todo:: NOT DOCUMENTED implement command interface'''
    return("get_ddimir_parameters NOT YET IMPLEMENTED ")


def set_hbac1_paramaters():
    '''SET_PARAMS_HBAC1 = SET_PARAMS_HBAC1

    .. todo:: NOT DOCUMENTED implement command interface'''
    return("set_hbac1_paramaters NOT YET IMPLEMENTED ")


def get_hbac1_parameters():
    '''GET_PARAMS_HBAC1 = GET_PARAMS_HBAC1

    .. todo:: NOT DOCUMENTED implement command interface'''
    return("get_hbac1_parameters NOT YET IMPLEMENTED ")


def set_cpeptide_paramaters():
    '''SET_PARAMS_CPEPTIDE = SET_PARAMS_CPEPTIDE

    .. todo:: NOT DOCUMENTED implement command interface'''
    return("set_cpeptide_paramaters NOT YET IMPLEMENTED ")


def get_cpeptide_parameters():
    '''GET_PARAMS_CPEPTIDE = GET_PARAMS_CPEPTIDE

    .. todo:: NOT DOCUMENTED implement command interface'''
    return("get_cpeptide_parameters NOT YET IMPLEMENTED ")


def disable_led_check():
    '''Command to disable the LED check

    :return: Command String

    '''
    return 'INS DISABLE_LED_CHECK'


def read_photodiode(led=1, time=2000, idx=0, digipot=255, blank=0):
    '''Function to perform a single intensity measurement using the photodiode
    and selected excitation LED.

    :param int LED: set excitation LED

    :param int Time: set duration of excitation LED

    :param int Index: array index

    :return: Command String

    '''
    cmd = CONFIG.get('OHCT', 'OHCT')

    command = 'INS {} {!s} {!s} {!s} {!s} {!s}'.format(cmd, led, time, idx, digipot, blank)
    return command


def move_optics_head(position):
    '''Function to move the optical head to a calibrated position in order to perform
    one of the six optical HCT readings required to calculate the HCT value

    :param int Position: position to move the optical head to

    :return: Command String

    '''
    cmd = CONFIG.get('OHCT', 'OHCTMOV')

    command = 'INS {} {!s}'.format(cmd, position)
    return command


def calculate_hct_from_data():
    '''Function to calculate the HCT value from optical HCT readings obtained

    :return: Command String

    '''
    cmd = CONFIG.get('OHCT', 'OHCTCALC')

    command = 'INS {}'.format(cmd)
    return command


def update_hct_calibration_coefficients():
    '''INS OHCTCALIB

    .. todo:: NOT DOCUMENTED implement command interface'''
    return("update_hct_calibration_coefficients NOT YET IMPLEMENTED ")


def simulate_htc_data():
    '''INS SOHCTDATA

    .. todo:: NOT DOCUMENTED implement command interface'''
    return("simulate_htc_data NOT YET IMPLEMENTED ")


# ECHEM
def set_strip_pin_detection():
    '''INS SSDP

    Set Strip Detection Pin

    .. todo:: NOT DOCUMENTED implement command interface'''
    return("simulate_htc_data NOT YET IMPLEMENTED ")


def set_fill_pin():
    '''INS SFP

    Set Fill Pin

    .. todo:: NOT DOCUMENTED implement command interface'''
    return("set_fill_pin NOT YET IMPLEMENTED ")


def set_other_pin():
    '''INS SOP

    Set Other Pin

    .. todo:: NOT DOCUMENTED implement command interface'''
    return("set_other_pin NOT YET IMPLEMENTED ")


def update_sample_type_contact_thresholds(contact_id, contact_type, break_threshold, make_threshold):
    '''INS SPST

        Update Sample Type Contact Thresholds
    
        :param int contact_id
        :param int contact_type
        :param float break_threshold
        :param float make_threshold
    '''
    cmd = CONFIG.get('ECHEM', 'SPST')
    command = 'INS {} {!s} {!s} {!s} {!s}'.format(cmd, contact_id, contact_type, break_threshold, make_threshold)
    return command

def set_instrument_temperature(enable=1, temperature=44, timeout=120000):
    '''INS HTR
        API to modify the heater temperature control system
        :param enable
        :param temperature
        :param float timeout
    '''
    cmd = CONFIG.get('HTR', 'HTR')
    command = 'INS {} {!s} {!s} {!s}'.format(cmd, enable, temperature, timeout)
    return command

def ramp_instrument_temperature(temperature=30, timeout=""):
    '''INS HTR_RAMP
        API to modify the heater temperature at a consistent rate
        :param temperature (30-67)
        :param timeout (default 30s)
    '''
    cmd = CONFIG.get('HTR', 'HTR_RAMP')
    command = 'INS {} {!s} {!s}'.format(cmd, temperature, timeout)
    return command

# SPECTRO
def move_to_channel_position():
    '''INS SPPOS

    Move to spectrometer channel position

    .. todo:: NOT DOCUMENTED implement command interface'''
    return("move_to_channel_position NOT YET IMPLEMENTED ")


def single_spectrometer_reading():
    '''INS SPM

    Single Spectrometer Reading

    .. todo:: NOT DOCUMENTED implement command interface'''
    return("single_spectrometer_reading NOT YET IMPLEMENTED ")


def spectrometer_head_move(pos, speed=''):
    '''
    INS SPT
    This API moves the spectrometer to a specified position, relative to the home switch
    :param pos: <int> : The position to move to [0-4150]
    :param speed: <int> : Defines the speed of the move [0-4150] default:1000
    '''

    cmd = CONFIG.get('OPTICAL_HEAD', 'SPT')
    return 'INS {} {!s} {!s}'.format(cmd, pos, speed)


def spectrometer_head_relative_move(pos, speed=''):
    '''
    INS SPTR
    This API moves the spectrometer to a specified number of steps, from the current position
    :param pos: <int> : The position to move to [-4150-4150]
    :param speed: <int> : Defines the speed of the move [0-4150] default:1000
    '''

    cmd = CONFIG.get('OPTICAL_HEAD', 'SPTR')
    return 'INS {} {!s} {!s}'.format(cmd, pos, speed)


def spectrometer_move_sph(direction):
    """

    @param direction: Home (0) or Away (1)
    @return:command string
    """
    cmd = CONFIG.get('OPTICAL_HEAD', 'SPH')
    return 'INS {} {!s}'.format(cmd, direction)


def perform_temporal_spectrometer_scan():
    '''INS SPTM

    Perform temporal (INR type) spectrometer scan

    .. todo:: NOT DOCUMENTED implement command interface'''
    return("move_to_channel_position NOT YET IMPLEMENTED ")


def set_excitation_enabled_disabled(enbl):
    '''INS SPLED

        Turn the spectrometer LED ON/OFF

        :param int enbl: 0 for Off or 1 for On

        :return: console output

    '''
    cmd = CONFIG.get('SPECTRO', 'SPLED')
    return 'INS {} {!s}'.format(cmd, enbl)


def scan_spectrometer_channel(channel, wet_scan, step_size='', spectra_per_position='',
                              highToLowIntegrationTimes='', numberOfDummyScans=''):
    """Serial command interface for SPSC

        :param int channel: Channel to be scanned
        :param int wet_scan: 0 for False or 1 for True
        :param optional int step_size: Number of optics head steps between each series of measurements
        :param optional int spectra_per_position: Number of spectrometer measurements to take at each position
        :param optional int highToLowIntegrationTimes: 0 for short to long, 1 for long to short
        :param optional int numberOfDummyScans: 0-10 dummy scans done before real scans
        :return: Command String
    """
    __require_earlier_params(["step_size", "spectra_per_position", "highToLowIntegrationTimes", "numberOfDummyScans"])

    cmd = CONFIG.get('SPECTRO', 'SPSC')

    command = 'INS {} {!s} {!s} {!s} {!s} {!s} {!s}'.format(
        cmd,
        channel,
        wet_scan,
        step_size,
        spectra_per_position,
        highToLowIntegrationTimes,
        numberOfDummyScans
    )

    return command


def spectrometer_scan_measurement_parameters(index_number=0,
                                             integration_time=None,
                                             delay_time=20,
                                             excitation_time=100,
                                             excitation_mode=3,
                                             wavelength_min = 515,
                                             wavelength_max = 530,
                                             dark_current_measure=None,
                                             sample_count=None,
                                             no_send=False):
    '''Serial command interface for SSCPARAM


        :param int index_number: Index of the spectrometer parameters to be modified (0-2).

        :param int integration_time: The integration time to be used for the spectrometer measurement in ms (1-200).

        :param int delay_time: The delay period from measurement sequence - start of the spectrom. integration (0-100000).

        :param int excitation_time: The time the excitation LED is enabled for (0-100000).

        :param int excitation_mode: The excitation mode for the measurement (0-3).

        :param int wavelength_min: Minimum wavelength to be sampled (500 - 650).

        :param int wavelength_max: Maximum wavelength to be sampled (500 - 650)

        :param int dark_current_measure: Selects dark current mode (0-2)

        :param int sample_count: Number of spectra samples to average (1-32)

        :return: console output

    '''

    if integration_time is None:

        if index_number == 0:
            integration_time = 50
        elif index_number == 1:
            integration_time = 25
        elif index_number == 2:
            integration_time = 5
        else:
            raise ValueError(
                'The Value %s for index_number is not permitted ' % index_number)

    cmd = CONFIG.get('SPECTRO', 'SSCPARAM')
    command = 'INS {} {!s} {!s} {!s} {!s} {!s} {!s} {!s}'.format(
        cmd,
        index_number,
        integration_time,
        delay_time,
        excitation_time,
        excitation_mode,
        wavelength_min,
        wavelength_max
    )
    if sample_count and not dark_current_measure:
        # Default value needed for later positional argument
        dark_current_measure = 1
    if dark_current_measure:
        command += ' {!s}'.format(dark_current_measure)
    if sample_count:
        command += ' {!s}'.format(sample_count)
    if not no_send:
        output = SERIAL.send_command(command)
        return output
    else:
        return command


def spectrometer_scan_measurement(start_position='',
                                  step_size='',
                                  number_of_positions='',
                                  spectra_per_position=''
                                  ):
    """Serial command interface for SSC

        :param optional int start_position: First scan position
        :param optional int step_size: Steps between positions
        :param optional int number_of_positions: Number of positions
        :param optional int spectra_per_position: Scans per position
        :return: Command String
    """
    __require_earlier_params(["start_position", "step_size", "number_of_positions", "spectra_per_position"])

    cmd = CONFIG.get('SPECTRO', 'SSC')
    command = 'INS {} {!s} {!s} {!s} {!s}'.format(cmd,
                                                  start_position,
                                                  step_size,
                                                  number_of_positions,
                                                  spectra_per_position)

    return command


def spectrometer_edge_detect(assay_index, analysis_wavelength, channel_index, transition_type, offset1, offset2,
                             range_start=None, range_end=None):
    '''Serial command interface for EDGEDETECT


        :param int assay_index: Assay which will be assigned the channel location

        :param int analysis_wavelength: Wavelength to be  analysed

        :param int channel_index: Assay channel for which the SCDLS parameters are written

        :param int transition_type: 0: light to dark / 1: dark to light

        :param float offset1: Offset to be added to the start position of the channel
        
        :param float offset2: Offset to be added to the stop position of the channel

        :param Optional float range_start: Start of the valid range for a detected edge before offsets are applied

        :param Optional float range_end: End of the valid range for a detected edge before offsets are applied

        :return: Command String


    '''
    cmd = CONFIG.get('SPECTRO', 'EDGEDETECT')
    command = 'INS {!s} {!s} {!s} {!s} {!s} {!s} {!s}'.format(cmd,
                                                              assay_index,
                                                              analysis_wavelength,
                                                              channel_index,
                                                              transition_type,
                                                              offset1,
                                                              offset2,
                                                              )
    if range_start and range_end:
        command += ' {!s} {!s}'.format(range_start, range_end)
    return command


def detect_spectrometer_scan_channel(assay,
                                     edge_proportion=0.5,
                                     analasys_wavelength=520,
                                     pixel_combination_mechanism=1,
                                     binning_half_width=1
                                     ):
    '''Serial command interface for SCD

        :param int assay: First scan position

        :param float edge_proportion: Steps between positions

        :param int analasys_wavelength: Number of positions

        :param int pixel_combination_mechanism: Scans per position

        :return: Command String

    '''
    cmd = CONFIG.get('SPECTRO', 'SCD')
    command = 'INS {} {!s} {!s} {!s} {!s} {!s}'.format(
        cmd,
        assay,
        edge_proportion,
        analasys_wavelength,
        pixel_combination_mechanism,
        binning_half_width
    )
    return command


def simulate_spectrum():
    '''Serial command interface for SPS

        :return: Command String

        .. todo:: CHECK THIS IS STILL VALID after POC-1288

    '''
    cmd = CONFIG.get('SPECTRO', 'SPS')
    command = 'INS {}'.format(cmd)
    return command


def get_spectrometer_measurement_data(index=0):
    '''Serial command interface for SPD

        :param int index: The index of the desired spectrum

        :return: Command String

    '''
    cmd = CONFIG.get('SPECTRO', 'SPD')
    command = 'INS {} {!s}'.format(cmd, index)
    return command


def get_scan_data(data_type, channel, wet_dry):
    '''Serial command interface for SPDG - INS SPDG

        :param int data_type: The data type to be printed.

        :param int channel: The channel to which the results pertain.

        :param int wet_dry: Selects whether the wet or dry is printed.

        :return: Command String

    '''

    cmd = CONFIG.get('SPECTRO', 'SPDG')
    command = 'INS {} {!s} {!s} {!s}'.format(cmd, data_type, channel, wet_dry)
    return command


def show_spectrometer_register_dump():
    '''Serial command interface for  SPREG

        :return: Command String

    '''
    cmd = CONFIG.get('SPECTRO', 'SPREG')
    command = 'INS {}'.format(cmd)
    return command


def spectro_calc_and_set_fluoro_corr(target_result, channel, waveband, fluoro_corr_index):
    '''Serial command interface for  SPECTRO_CALC_AND_SET_FLUORO_CORR
        Description: This command is used to calculate the fluorophore correction factors in case where the calibration strip 
        response for the new fluorophore has a known expected response. This command shall divide the selected previously acquired 
        optical signal by the expected result and store the result in the index specified by fluoro_corr_index in EEPROM.
        
        :param target_result: Expected result for the fluorophore calibration
        
        :param int channel: Channel to perform the calibration on
        
        :param int waveband: Waveband to perform the calibration on
        
        :param int fluoro_corr_index: Index to store the calculated result

        :return: Command String

    '''
    cmd = CONFIG.get('SPECTRO', 'SPECTRO_CALC_AND_SET_FLUORO_CORR')
    command = 'INS {} {!s} {!s} {!s} {!s}'.format(cmd, target_result, channel, waveband, fluoro_corr_index)
    return command


def optical_channel_define(e_channel, left_edge, right_edge):
    '''Serial command interface for OCCONFIG

        :param int e_channel: The channel to set the position of 0-3

        :param int left_edge: The location (in steps) of the left edge of the channel 0-4000

        :param int right_edge: The location (in steps) of the right edge of the channel 0-4000

        :return: Command String

    '''
    cmd = CONFIG.get('SPECTRO', 'OCCONFIG')
    command = 'INS {} {!s} {!s} {!s}'.format(
        cmd, e_channel, left_edge, right_edge)
    return command


def spectro_scan_self_tst(start_wavelength="", end_wavelength="", tolerance=""):
    '''Serial command interface for SPECTRO_SCAN_SELF_TEST

        :return: Command String

    '''
    cmd = CONFIG.get('SPECTRO', 'SPECTRO_SCAN_SELF_TEST')
    if start_wavelength:
        if tolerance:
            command = 'INS {} {!s} {!s} {!s}'.format(cmd, start_wavelength, end_wavelength, tolerance)
        else:
            command = 'INS {} {!s} {!s}'.format(cmd, start_wavelength, end_wavelength)
    else:
        command = 'INS {}'.format(cmd)
    return command


def spectro_self_tst_get_start_wavelength():
    '''Serial command interface for SPECTRO_SELF_TEST_GET_START_WAVELENGTH
        :return: Command String
    '''
    cmd = CONFIG.get('SPECTRO', 'SPECTRO_SELF_TEST_GET_START_WAVELENGTH')
    command = 'INS {} '.format(cmd)
    return command

def spectro_self_tst_set_start_wavelength(start_wavelength):
    '''Serial command interface for SPECTRO_SELF_TEST_SET_START_WAVELENGTH
       :return: Command String
    '''
    cmd = CONFIG.get('SPECTRO', 'SPECTRO_SELF_TEST_SET_START_WAVELENGTH')
    command = 'INS {} {}'.format(cmd,start_wavelength)
    return command

def spectro_self_tst_get_end_wavelength():
    '''Serial command interface for SPECTRO_SELF_TEST_GET_END_WAVELENGTH
        :return: Command String
    '''
    cmd = CONFIG.get('SPECTRO', 'SPECTRO_SELF_TEST_GET_END_WAVELENGTH')
    command = 'INS {} '.format(cmd)
    return command

def spectro_self_tst_set_end_wavelength(end_wavelength):
    '''Serial command interface for SPECTRO_SELF_TEST_SET_END_WAVELENGTH
        :return: Command String
    '''
    cmd = CONFIG.get('SPECTRO', 'SPECTRO_SELF_TEST_SET_END_WAVELENGTH')
    command = 'INS {} {}'.format(cmd,end_wavelength)
    return command

def spectro_self_tst_get_tolerance():
    '''Serial command interface for SPECTRO_SELF_TEST_GET_TOLERANCE
        :return: Command String
    '''
    cmd = CONFIG.get('SPECTRO', 'SPECTRO_SELF_TEST_GET_TOLERANCE')
    command = 'INS {} '.format(cmd)
    return command

def spectro_self_tst_set_tolerance(tolerance):
    '''Serial command interface for SPECTRO_SELF_TEST_SET_TOLERANCE
        :return: Command String
    '''
    cmd = CONFIG.get('SPECTRO', 'SPECTRO_SELF_TEST_SET_TOLERANCE')
    command = 'INS {} {}'.format(cmd,tolerance)
    return command

def get_mean_diff(st_log):
    MEAN_DIFF_PATTERN = r"MeanDiff: ([\d.]+)"

    mean_diff = re.findall(MEAN_DIFF_PATTERN, st_log)

    return mean_diff

def process_spectometer_channel_Scan(
    assey,
    wavelength=520,
    chan_width_min=0,
    chan_width_max=0,
    peak_percent=0.7,
    min_peak_sep=200,
):
    '''Serial command interface for SCDLS

        :param int assey: The assay which will be assigned the channel location

        :param int wavelength: Wavelength to be analysed

        :param int chan_width_min: Minimum allowable channel width

        :param int chan_width_max: Maximum allowable channel width

        :param int peak_percent: Threshold as a percentage of the higher peak

        :param int min_peak_sep: Minimum number of steps away to be counted

        :return: Command String

    '''
    cmd = CONFIG.get('SPECTRO', 'SCDLS')

    command = 'INS {} {!s} {!s} {!s} {!s} {!s} {!s}'.format(
        cmd, assey, wavelength, chan_width_min, chan_width_max, peak_percent, min_peak_sep)
    return command

# FLUIDICS


def fill_detection_enable(enable, detection_threshhold=1):
    '''Serial command interface for FD


        :param int bool enable: Enable or Disable Fluid detection 0 False 1 True

        :param float detection_threshhold: Threshold voltage

        :return: Command String

    '''
    cmd = CONFIG.get('FLUIDICS', 'FD')
    command = 'INS {} {!s} {!s}'.format(cmd, enable, detection_threshhold)
    return command


def get_fill_detection_data():
    '''Serial command interface for FD_GET


        :return: Command String

    '''
    cmd = CONFIG.get('FLUIDICS', 'FD_GET')
    command = 'INS {}'.format(cmd)
    return command


def fluid_move(channels, target_position, ramp_speed=None, timeout=None,
               compensation_mode=None, overshoot_compensation=None, dry_check_enabled=None,
               minimum_timeout=None):
    '''Serial command interface for  FMOV

        :param int channels: Channels to move

        :param int bool target_position: Target Position

        :param int ramp_speed: Ramp Speed

        :param int timeout: Timeout in ms

        :param int compensation_mode: Compensation mode used when fluid movement completes

        :param float overshoot_compensation: Overshoot compensation level

        :param int dry_check_enabled: Perform dry check

        :param minimum_timeout: Minimum timeout

        :return: Command String

    '''
    __require_earlier_params(["ramp_speed", "timeout", "compensation_mode", "overshoot_compensation",
                              "dry_check_enabled", "minimum_timeout"])
    
    cmd = CONFIG.get('FLUIDICS', 'FMOV')
    command = 'INS {} {!s} {!s} {!s} {!s} {!s} {!s} {!s} {!s}'.format(
        cmd, channels, target_position, (ramp_speed or ""), (timeout or ""), (compensation_mode or ""),
        (overshoot_compensation or ""), (dry_check_enabled or ""), (minimum_timeout or ""))
    return command


def fluid_mix(channels, mix_lower_position, frequency=None, timeout=None, cycles=None, mix_type=None,
              mix_down_stroke_proportion=None, open_loop_compensation=None, dac_offset=None, dac_magnitude=None):
    '''Serial command interface for mixing fluid

    :param int channels: channels to mix

    :param int mix_lower_position: mix low position

    :param float frequency: mixing frequency

    :param int timeout: timeout

    :param int cycles: number of mixing cycles

    :param int mix_type: mixing type

    :param float mix_down_stroke_proportion: mixing down stroke proportion

    :param float open_loop_compensation: open loop compensation factor

    :param int dac_offset: DAC offset

    :param int dac_magnitude: DAC magnitude

    '''
    __require_earlier_params(["frequency", "timeout", "cycles", "mix_type", "mix_down_stroke_proportion",
                              "open_loop_compensation", "dac_offset", "dac_magnitude"])

    cmd = CONFIG.get('FLUIDICS', 'FMIX')
    command = 'INS {} {!s} {!s} {!s} {!s} {!s} {!s} {!s} {!s} {!s} {!s}'.format(
        cmd, channels, mix_lower_position, (frequency or ""), (timeout or ""), (cycles or ""), (mix_type or ""),
        (mix_down_stroke_proportion or ""), (open_loop_compensation or ""), (dac_offset or ""), (dac_magnitude or ""))
    return command

# PIEZO


def piezo_voltage(channels, target_voltage, ramp_rate=1):
    '''Serial command interface for  PV

        :param int channels: Channels to control

        :param float target_voltage: Target Voltage (Volts)

        :param float ramp_rate: Ramp Rate

        :return: Command String

    '''
    cmd = CONFIG.get('PIEZO', 'PV')
    command = 'INS {} {!s} {!s} {!s}'.format(
        cmd, channels, target_voltage, ramp_rate)
    return command

# BARCODE

#::TODO: from config

def bcr_read():
    '''Serial command interface for reading the barcode nr.

    :return: Command String

    '''

    cmd = CONFIG.get('BARCODE', 'BCRREAD')
    command = 'INS {}'.format(cmd)
    return command


def calc_inr_stdd(point_one, point_two, threshold):
    '''Serial command interface for setting the params
    for calculating the standard deviation on baseline.

    :param int point_one: first point to start calculating the STDD

    :param int point_two: second point to end calculating the STDD

    :param float threshold: threshold for the stdd on baseline.

    :return: Command String

    '''

    cmd = CONFIG.get('ASSAY', 'CALC_INR_STDD')
    command = 'INS {} {!s} {!s} {!s}'.format(
        cmd, point_one, point_two, threshold)
    return command


def clot_time_slope_check(threshold, point_two):
    '''Serial command interface for setting the params
    for checking the clot time slope

    :param int point_two: end index when to stop calculating the slope

    :param float threshold: threshold for the clot time slope

    :return: Command String

    '''

    cmd = CONFIG.get('ASSAY', 'CTSC')
    command = 'INS {} {!s} {!s}'.format(
        cmd, threshold, point_two)
    return command


def fluorophore_check(assay_channel, start_wavelength, end_wavelength,
                      min_threshold, max_threshold, start_position=None, end_position=None):
    '''Serial command interface for setting the params
    for checking the fluorophore threshold

    :param int assay_channel: channel to perform the check on

    :param int start_wavelength: start of wavelength band

    :param int end_wavelength: end of wavelength band

    :param float min_threshold: minimum threshold

    :param float max_threshold: maximum threshold

    :param int start_position: channel start (optional)

    :param int end_position: channel end (optional)

    :return: Command String

    '''
    __require_earlier_params(["start_position", "end_position"])

    cmd = CONFIG.get('ASSAY', 'FLUOROPHORE_CHECK')
    command = 'INS {} {!s} {!s} {!s} {!s} {!s} {!s} {!s}'.format(
        cmd, assay_channel, start_wavelength, end_wavelength,
        min_threshold, max_threshold, (start_position or ""), (end_position or ""))
    return command


def thresh_check(assay_channel, start_wavelength, end_wavelength,
                      min_threshold, max_threshold, start_position=None, end_position=None):
    '''Serial command interface for setting the params
    for checking the average measured value is between thresholds

    :param int assay_channel: channel to perform the check on

    :param int start_wavelength: start of wavelength band

    :param int end_wavelength: end of wavelength band

    :param float min_threshold: minimum threshold

    :param float max_threshold: maximum threshold

    :param int start_position: channel start (optional)

    :param int end_position: channel end (optional)

    :return: Command String

    '''
    __require_earlier_params(["start_position", "end_position"])

    cmd = CONFIG.get('ASSAY', 'THRESH_CHECK')
    command = 'INS {} {!s} {!s} {!s} {!s} {!s} {!s} {!s}'.format(
        cmd, assay_channel, start_wavelength, end_wavelength,
        min_threshold, max_threshold, (start_position or ""), (end_position or ""))
    return command


def calculate_aos(channel_bitfield, output_channel_index, waveband_index, var_limit=None):
    '''Serial command interface for setting the params
    for calculating the average of several optical signals

    :param int channel_bitfield: channels to include in averaging

    :param int output_channel_index: channel to write the result of the averaging to (overwriting
            the optical signal value for the channel)

    :param int waveband_index: waveband to carry out the averaging over
    
    :param float var_limit: variation limit allowed in percentage

    :return: Command String

    '''

    cmd = CONFIG.get('ASSAY', 'AOS')
    command = 'INS {} {!s} {!s} {!s} {!s}'.format(
        cmd, channel_bitfield, output_channel_index, waveband_index, (var_limit or ""))
    return command


def spectro_set_fluoro_corr(index="", value=""):
    '''Serial command interface for setting the params
    for setting the specific fluorophore correction values stored in the MCU EEPROM

    :param int index: Index of particular correction value to set

    :param float value: The correction factor that the QOS will be divided by

    :return: Command String

    '''

    cmd = CONFIG.get('SPECTRO', 'SPECTRO_SET_FLUORO_CORR')
    command = 'INS {} {!s} {!s}'.format(
        cmd, index, value)
    return command


def spectro_get_fluoro_corr(index=""):
    '''Serial command interface for setting the params
    for retrieving the fluorophore correction value stored in the MCU EEPROM

    :param int index: Index of particular correction value to get

    :return: Command String

    '''

    cmd = CONFIG.get('SPECTRO', 'SPECTRO_GET_FLUORO_CORR')
    command = 'INS {} {!s}'.format(
        cmd, index)
    return command


def spectro_get_cal_values():
    '''Serial command interface for setting the params
    for retrieving the spectrometer calibration values.

    :return: Command String
    
    '''
    
    cmd = CONFIG.get('SPECTRO', 'SPECTRO_CAL_VALUES_PRINT')
    command = 'INS {}'.format(
        cmd)
    return command
    

def get_optical_values():
    '''Serial command interface for setting the params
    for getting the optical values

    :return: Command String

    '''

    cmd = CONFIG.get('ASSAY', 'GET_OPTICAL_VALUES')
    command = 'INS {}'.format(
        cmd)
    return command


def get_spectro_meas_params(scan_type):
    '''Serial command interface for getting the spectro
    measurement parameters
    
    :param int scan_type: 1=temporal, 2=spatial

    :return: Command String

    '''
    
    cmd = CONFIG.get('SPECTRO', 'SPECTRO_MEAS_PARAMS_PRINT')
    command = 'INS {} {!s}'.format(cmd, scan_type)
    return command


def get_params_time_based_assay():
    '''Serial command interface for getting the time
    based assay parameters.

    :return: Command String

    '''
    cmd = 'GET_PARAMS_TIME_BASED_ASSAY'
    command = 'INS {}'.format(cmd)
    return command
    

# Operator commands
def operator_list():
    return 'opr list'


def operator_add(username, password, salutation, forename, initial, surname, level, exp_day, exp_month, exp_year):
    return 'opr add {0} {1} {2} {3} {4} {5} {6} {7} {8} {9}'.format(
        username, password, salutation, forename, initial, surname, level, exp_day, exp_month, exp_year)


def operator_reset():
    return 'opr reset'


def operator_delete(username):
    return 'opr del {}'.format(username)


def operator_print(username):
    return 'opr print {}'.format(username)

# QC Policy Commands
def qc_add_patient_tst(lot_number, lot_expiry, test_type, test_time, total_solutions, test_acceptance, isQualitative):
    return 'qc patst {0} {1} {2} {3} {4} {5} {6}'.format(lot_number, lot_expiry, test_type, test_time, total_solutions, test_acceptance, isQualitative)


def qc_add_qc_tst(lot_number, lot_expiry, test_type, test_time, total_solutions, sol_index, qc_sol_test_result, test_acceptance):
    return 'qc qctst {0} {1} {2} {3} {4} {5} {6} {7}'.format(
        lot_number, lot_expiry, test_type, test_time, total_solutions, sol_index, qc_sol_test_result, test_acceptance)


def qc_list():
    return 'qc list'


def qc_status(lot_number, test_type, test_time=''):
    return 'qc status {0} {1} {2}'.format(lot_number, test_type, test_time)


def settings_add_qc(qc_policy_setting, qc_policy_value):
    return 'settings add QC{} {}'.format(qc_policy_setting, qc_policy_value)
        
def settings_add_testtype(test_type_id, number_of_sample_types_0, number_of_results_mod_0):
    return 'settings add TestType {} {} {}'.format(
        test_type_id, number_of_sample_types_0, number_of_results_mod_0)


def settings_load():
    return 'settings load'


def factory_reset():
    return 'facrst'


# Heater temperature
def enable_htr_debug_logging(enable=True):
    """Construct serial command for enabling/disabling heater debug logging.

        :param boolean enable: Set True to enable the HTR logging, default True
         :return function that returns the serial command
    """
    DEBUG_CONDITION = "HTRDBG"
    cmd = DEBUG_CONDITION
    command = 'INS {} {!s}'.format(cmd, 1 if enable else 0)
    return command
    
    
def start_temp_reporting():
    return 'ins htrdbg 1'


def stop_temp_reporting():
    return 'ins htrdbg 0'


def get_temp_details():
    return 'ins htr'


def get_optical_cal_values_from_eeprom():
    return 'ins optical_cal_values_print'


def print_lot_script(script_filename):
    return 'file print lot\\{}'.format(script_filename)


def bladder_liftup(channels, speed=None, timeout=None, minimum_timeout=None):
    '''Serial command interface for  FLIFTUP

        :param int channels: Channels to move

        :param int ramp_speed: Rate of change of piezo voltage

        :param int timeout: Timeout in ms

        :return: Command String

    '''
    __require_earlier_params(["speed", "timeout", "minimum_timeout"])
    
    cmd = CONFIG.get('FLUIDICS', 'FLIFTUP')
    command = 'INS {} {!s} {!s} {!s} {!s}'.format(
        cmd, channels, (speed or ""), (timeout or ""), (minimum_timeout or ""))
    return command.strip()

def ins_print_meas_params():
    '''Serial command interface for INS PRINT_MEAS_PARAMS

    :return: Command String

    '''
    
    command = 'INS PRINT_MEAS_PARAMS'
    return command


def map_piezos_to_fluidic_channel(channel, piezo_flags):
    """API command to map a Fluidic channel to Piezo/s. Multiple piezos can be mapped to a single channel but the same
    piezo cannot be mapped to multiple channels. This command should be called per channel. There is no need to call this
    function  if any channel is not present on the assay.
    Note: FSP_CLEAR should be called once before calling FSP_SET

    :param string channel:  the channel to map piezos to, e.g. '2'

    :param string piezo_flags: A bitmap indicating which Piezos to map the channel to, e.g. '3' to map piezos 1 and 2

    :return: Command string with parameters
    """
    return 'INS FSP_SET {} {}'.format(channel, piezo_flags)


def clear_piezo_mappings():
    """This command clears all the existing Piezo mapping to all channels.  This command should be called before re-mapping
    the fluidics channel to Piezo/s.
    """
    return 'INS FSP_CLEAR'


# Development commands fo:r DEBUG use only
def dev_corrupt_calspectro(corr_option=0):
    '''Serial command interface for DEV CORRUPT CALSPECTRO

    :return: Command String

    '''
    cmd = 'DEV CORRUPT CALSPECTRO'
    command = '{} {!s}'.format(cmd, corr_option)
    return command


def dev_corrupt_caloptical(corr_option=0):
    '''Serial command interface for DEV CORRUPT CALOPTICAL

    :return: Command String

    '''
    cmd = 'DEV CORRUPT CALOPTICAL'
    command = '{} {!s}'.format(cmd, corr_option)
    return command


def dev_print_optical_values():
        '''Function to print optical calibration values to the terminal

        :return: Command String

        '''
        command = 'INS optical_cal_values_print'
        return command

@nottest
def test_result_request(result_num):
    '''Serial command TR REQUEST
    Show the specified test result in the format of a GetFromInstrument GetTestResultBySequenceNumber request response.
    (used by middleware) Response defined in P0018-DOUT-00006.
    '''
    return 'TR REQUEST {!s}'.format(result_num)

@nottest
def add_test_results(result_type='patient', num_to_add=1):
    '''
    Add 1 or more test results with dummy data
    @param result_type: str: type of test to add.  This can be patient or qc,
    @param num_to_add: int: number of test results to add
    @return: command as a string with number parameter
    '''
    if result_type.lower() == 'qc':
        return "TR QCADD {!s}".format(num_to_add)
    else:
        return "TR ADD {!s}".format(num_to_add)

def load_pix_data(sequence_number):
    """
    Load the raw spectrometer readings from a .PIX file (scan audit log). When file/data has been successfully loaded
    in RAM, user can extract the raw readings using SPDG command.
    @param sequence_number: str: test sequence number of the test whose scan data you want to load, e.g. "1234"
    @return: command as string with filename parameter
    """
    pix_filename = sequence_number.zfill(8)
    return "INS LOADPIX {}".format(pix_filename)


if __name__ == '__main__':
    '''
        # QOS : both start and end pos specified
    '''
    expected_cmd = "INS QOS 1 0 465 675 2 1000 3000"
    out_cmd = quantify_optical_signal('1', '0', '465', '675', '2', start_pos='1000', end_pos='3000')
    assert out_cmd.strip() == expected_cmd, "Unexpected output from quantify_optical_signal : {}".format(out_cmd)

    '''
        # QOS : start pos not specified, but end position is - raises an exception
    '''
    expected_cmd = out_cmd = None
    exception_caught = False
    try:
        out_cmd = quantify_optical_signal('1', '0', '465', '675', '2', end_pos='3000')
    except AssertionError as e:
        exception_caught = True
        assert e.message == "application.quantify_optical_signal: If end_pos is supplied, start_pos is a required parameter", "Unexpected assertion : {}".format(e.message)
    finally:
        assert exception_caught, "There was no exception thrown when one was expected"
        assert out_cmd == expected_cmd, "Unexpected output from quantify_optical_signal : {}".format(out_cmd)

    '''
        # FMOV : all optional params specified
    '''
    expected_cmd = "INS FMOV 1 3 1.5 65 2 0 1 40000"
    out_cmd = fluid_move('1', '3', ramp_speed='1.5', timeout='65', compensation_mode='2', overshoot_compensation='0',
                         dry_check_enabled='1', minimum_timeout='40000')
    assert out_cmd.strip() == expected_cmd, "Unexpected output from fluid_move : {}".format(out_cmd)

    '''
        # FMOV : no optional params specified
    '''
    expected_cmd = "INS FMOV 1 3"
    out_cmd = fluid_move('1', '3')
    assert out_cmd.strip() == expected_cmd, "Unexpected output from fluid_move : {}".format(out_cmd)
    
    '''
        # FMOV : timeout not specified, but following parameters are - raises an exception
    '''
    expected_cmd = out_cmd = None
    exception_caught = False
    try:
        out_cmd = fluid_move('1', '3', ramp_speed='1.5', compensation_mode='2', overshoot_compensation='0',
                             dry_check_enabled='1', minimum_timeout='40000')
    except AssertionError as e:
        exception_caught = True
        assert e.message == "application.fluid_move: If compensation_mode is supplied, timeout is a required parameter", "Unexpected assertion : {}".format(e.message)
    finally:
        assert exception_caught, "There was no exception thrown when one was expected"
        assert out_cmd == expected_cmd, "Unexpected output from fluid_move : {}".format(out_cmd)

    print("Done!")
