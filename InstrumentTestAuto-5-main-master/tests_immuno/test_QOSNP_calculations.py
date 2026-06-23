'''
Testing Immuno Assay - focusing on QOSNP command calculations.

Created on 27th of February 2020

@author: TP

Check QOSNP calculations

Ref: 8256 0596 Embedded Application APIs

'''

from __future__ import absolute_import
from framework.GPIO.gpio_constants import LED_LOOKUP
from framework.immuno.base_test_immuno import BaseTestImmuno, MINIMAL_PAUSE
from framework.immuno.immuno_calculations import TestQOSCalculations
from framework.immuno.immuno_constants import CHANNEL_0, CHANNEL_1, CHANNEL_2

LEFT_EDGE_1 = 1900
RIGHT_EDGE_1 = 2700
LEFT_EDGE_2 = 2700
RIGHT_EDGE_2 = 3500
LEFT_EDGE_3 = 3500
RIGHT_EDGE_3 = 4100

WAVELENGTH_MIN_START = 500
WAVELENGTH_MAX_START = 580

STEP_SIZE = 15
NUM_OF_SPECTRA_PER_POS = 3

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
WAVEBAND_INDEX_AOS = 1
CHANNEL_AOS = 3
        
NUM_OF_PIXELS = 1

NOMINAL_WAVELENGTH_START = 540

TOLERANCE_DEFAULT = 5
TOLERANCE_ZERO = 0
TOLERANCE_START = 40

OFFSET_NP = 5000

CHANNELS_BITFIELD_AOS = 7


class TestQOSNPCmd(BaseTestImmuno):
    
    TQOSC = TestQOSCalculations()

    @classmethod
    def setup_class(cls):
        super(TestQOSNPCmd, cls).setup_class()

    @classmethod
    def teardown_class(cls):
        super(TestQOSNPCmd, cls).teardown_class(format_sd=False)

    def setup_scans_for_QOSNP_command(self, wavelength_min, wavelength_max, ignoredryscan=False):
        ''' 
            The QOSNP command is highly dependent on other commands that need to run before it,
            so in order to test it the following API commands are sent to the instrument in this order:
            
            OCCONFIG 0 1900 2700
            SSCPARAM 0 50 2 52 2 500 560
            SSCPARAM 1 20 2 12 2 500 560
            SSCPARAM 2 10 2 4 2 500 560
            SPSC 0 0 15 3
            DELAY 2000
            SPSC 0 1 15 3
            QOSNP 0 0 1 530 0 5/0
            
        '''
        
        self.turn_off_led(LED_LOOKUP["LED_0"])
        
        self.optical_channel_define(CHANNEL_0, LEFT_EDGE_1, RIGHT_EDGE_1)
        
        self.spectrometer_scan_measurement_parameters(
            INDEX_NR_0, INT_TIME_0, DELAY_TIME, EXCITATION_TIME_0, EXCITATION_MODE, wavelength_min, wavelength_max)
        
        self.spectrometer_scan_measurement_parameters(
            INDEX_NR_1, INT_TIME_1, DELAY_TIME, EXCITATION_TIME_1, EXCITATION_MODE, wavelength_min, wavelength_max)

        self.spectrometer_scan_measurement_parameters(
            INDEX_NR_2, INT_TIME_2, DELAY_TIME, EXCITATION_TIME_2, EXCITATION_MODE, wavelength_min, wavelength_max)
        
        if not ignoredryscan:
            self.scan_spectrometer_channel(CHANNEL_0, DRY_SCAN, STEP_SIZE, NUM_OF_SPECTRA_PER_POS)
        
        self.turn_on_led(LED_LOOKUP["LED_0"])
        
        self.delay()
        
        self.scan_spectrometer_channel(CHANNEL_0, WET_SCAN, STEP_SIZE, NUM_OF_SPECTRA_PER_POS)

    def run_QOSNP_command(self, within_tolerance, nominal_wavelength, offset, ignoredryscan=False):
        ''' 
            Send QOSNP command with different parameters.
            
            QOSNP 0 0 1 nominal_wavelengt 0 5/0
            
            At the end, the QOSNP averaging calculations are verified by taking the dry and wet
            spectrometer data from the buffer and performing averaging and normalisation.
            
            Tolerance is 0nm for out of tolerance case
            Tolerance is 5nm for within tolerance case
            
        '''
        
        if offset:
            output = self.quantify_optical_signal_np(
            CHANNEL_0, WAVEBAND_INDEX, NUM_OF_PIXELS, nominal_wavelength, offset=OFFSET_NP, tolerance=TOLERANCE_DEFAULT, ignoredryscan=ignoredryscan)
        else:
        
            if within_tolerance == 2:
            
                output = self.quantify_optical_signal_np(
                CHANNEL_0, WAVEBAND_INDEX, NUM_OF_PIXELS, nominal_wavelength, tolerance=TOLERANCE_START, ignoredryscan=ignoredryscan)
            
            elif within_tolerance == 1:
            
                output = self.quantify_optical_signal_np(
                CHANNEL_0, WAVEBAND_INDEX, NUM_OF_PIXELS, nominal_wavelength, ignoredryscan=ignoredryscan)
            
            elif within_tolerance == 0:    
                output = self.quantify_optical_signal_np(
                CHANNEL_0, WAVEBAND_INDEX, NUM_OF_PIXELS, nominal_wavelength, tolerance=TOLERANCE_ZERO, ignoredryscan=ignoredryscan)
        
        return output

    def adjust_optical_params(self):
        ''' Helper method to run a QOSNP command sequence to determine
            what the maximum, minimum and nominal wavelengths are.'''
        
        self.setup_scans_for_QOSNP_command(WAVELENGTH_MIN_START, WAVELENGTH_MAX_START)
        
        output = self.run_QOSNP_command(within_tolerance=2, nominal_wavelength=NOMINAL_WAVELENGTH_START,
                                        offset=False)

        _, _, int_time, _, _ = self.return_qos_calculations_params(output)
        
        WAVELENGTH_MIN, WAVELENGTH_MAX, NOMINAL_WAVELENGTH = self.TQOSC.find_peak_and_set_wave_max_and_min(
            CHANNEL_0, NUM_OF_SPECTRA_PER_POS, int_time, INT_TIME_0, INT_TIME_1, INT_TIME_2, WAVELENGTH_MIN_START)
        
        return WAVELENGTH_MIN, WAVELENGTH_MAX, NOMINAL_WAVELENGTH

    def test_qosnp_command_peak_calculations_within_tolerance(self):
        ''' Verifying QOSNP Optical Signal Calculations.
        
            This test verifies QOSNP peak calculations when the peak is within tolerance.
            Tolerance is 5nm for within tolerance case. 
           
            It will quantify the optical signal of a spectrum generated
            by a fluorescence and a background measurement of the same type.
            First the maximum pixel value is found from searching all the 
            available scan and pixel data. If within tolerance of the chosen nominal wavelength, 
            this max pixel value is used and averaged
            over a specified number of pixels using the numOfPixels parameter. Else, the nominal
            wavelength is used and the corresponding value averaged in the same way.
            The value is normalised based on the integration time.
            The corresponding background max value is found and normalised.
            The background result is then taken away from the fluorescence result.   
   
        '''
           
        self.disable_led_check()
           
        self.logging.info(
            '*** Test Start: Verifying QOSNP Optical Signal Calculations - operation PEAK - peak within tolerance.')
         
        WAVELENGTH_MIN, WAVELENGTH_MAX, NOMINAL_WAVELENGTH = self.adjust_optical_params()
         
        self.logging.info('WAVELENGTH MAX, MIN AND NOMINAL WAVE are: {} {} {}'.
                          format(WAVELENGTH_MAX, WAVELENGTH_MIN, NOMINAL_WAVELENGTH))
        
        wavelengths = self.get_list_of_wavelengths(WAVELENGTH_MIN, WAVELENGTH_MAX)
                 
        self.sleep(MINIMAL_PAUSE)
        
        self.setup_scans_for_QOSNP_command(WAVELENGTH_MIN, WAVELENGTH_MAX)
         
        output = self.run_QOSNP_command(
            within_tolerance=1, nominal_wavelength=NOMINAL_WAVELENGTH, offset=False)
           
        dry_uut, wet_uut, int_time, offset, QOSNP_value_uut = self.return_qos_calculations_params(output)
     
        (peak_wavelength_used, peak_wavelength_calculated,
         dry_test, wet_test, QOSNP_value_test, method) = self.TQOSC.verify_QOSNP_calculations(
             CHANNEL_0, NUM_OF_SPECTRA_PER_POS, int_time, INT_TIME_0, INT_TIME_1, INT_TIME_2,
             WAVELENGTH_MIN, NUM_OF_PIXELS, wavelengths, nominal_wavelength=NOMINAL_WAVELENGTH, tolerance=TOLERANCE_DEFAULT)
         
        self.logging.info('Nominal wavelength is: {}'.format(NOMINAL_WAVELENGTH))  
        self.logging.info('Tolerance is: {}'.format(TOLERANCE_DEFAULT)) 
        self.logging.info('Offset is: {}'.format(offset))  
        self.logging.info('Peak Wavelength calculated is: {}'.format(peak_wavelength_calculated))
        self.logging.info('Peak wavelength used is: {}'.format(peak_wavelength_used))
        self.logging.info('Method used is: {}'.format(method))
             
        assert self.TQOSC.compare_QOSNP_calc_results(
            dry_test, wet_test, dry_uut, wet_uut, QOSNP_value_test, QOSNP_value_uut),\
            'ERROR: QOSNP Optical Signal calculations do not match.'
           
        self.logging.info(
            '*** Test Complete: Verifying QOSNP Optical Signal Calculations - operation PEAK - peak within tolerance.')

    def test_qosnp_command_peak_calculations_within_tolerance_ignore_dry(self):
        ''' Verifying QOSNP Optical Signal Calculations.

            This test verifies QOSNP peak calculations when the peak is within tolerance.
            Tolerance is 5nm for within tolerance case.

            It will quantify the optical signal of a spectrum generated
            by a fluorescence and a background measurement of the same type.
            First the maximum pixel value is found from searching all the
            available scan and pixel data. If within tolerance of the chosen nominal wavelength,
            this max pixel value is used and averaged
            over a specified number of pixels using the numOfPixels parameter. Else, the nominal
            wavelength is used and the corresponding value averaged in the same way.
            The value is normalised based on the integration time.
            The corresponding background max value is found and normalised.
            The background result is then taken away from the fluorescence result.

            Dry scan is run but QOSNP set to ignore it.

        '''

        self.disable_led_check()

        self.logging.info(
            '*** Test Start: Verifying QOSNP Optical Signal Calculations - operation PEAK - peak within tolerance, ignore dry scan')

        WAVELENGTH_MIN, WAVELENGTH_MAX, NOMINAL_WAVELENGTH = self.adjust_optical_params()

        self.logging.info('WAVELENGTH MAX, MIN AND NOMINAL WAVE are: {} {} {}'.
                          format(WAVELENGTH_MAX, WAVELENGTH_MIN, NOMINAL_WAVELENGTH))

        wavelengths = self.get_list_of_wavelengths(WAVELENGTH_MIN, WAVELENGTH_MAX)

        self.sleep(MINIMAL_PAUSE)

        self.setup_scans_for_QOSNP_command(WAVELENGTH_MIN, WAVELENGTH_MAX)

        output = self.run_QOSNP_command(
            within_tolerance=1, nominal_wavelength=NOMINAL_WAVELENGTH, offset=False, ignoredryscan=True)

        dry_uut, wet_uut, int_time, offset, QOSNP_value_uut = self.return_qos_calculations_params(output)

        (peak_wavelength_used, peak_wavelength_calculated,
         dry_test, wet_test, QOSNP_value_test, method) = self.TQOSC.verify_QOSNP_calculations(
            CHANNEL_0, NUM_OF_SPECTRA_PER_POS, int_time, INT_TIME_0, INT_TIME_1, INT_TIME_2,
            WAVELENGTH_MIN, NUM_OF_PIXELS, wavelengths, nominal_wavelength=NOMINAL_WAVELENGTH,
            tolerance=TOLERANCE_DEFAULT)

        self.logging.info('Nominal wavelength is: {}'.format(NOMINAL_WAVELENGTH))
        self.logging.info('Tolerance is: {}'.format(TOLERANCE_DEFAULT))
        self.logging.info('Offset is: {}'.format(offset))
        self.logging.info('Peak Wavelength calculated is: {}'.format(peak_wavelength_calculated))
        self.logging.info('Peak wavelength used is: {}'.format(peak_wavelength_used))
        self.logging.info('Method used is: {}'.format(method))

        assert self.TQOSC.compare_QOSNP_calc_results(
            dry_test=0, wet_test=wet_test, dry_uut=0, wet_uut=wet_uut, QOSNP_value_test=wet_test, QOSNP_value_uut=QOSNP_value_uut), \
            'ERROR: QOSNP Optical Signal calculations do not match.'

        self.logging.info(
            '*** Test Complete: Verifying QOSNP Optical Signal Calculations - operation PEAK - peak within tolerance, ignore dry scan')

    def test_qosnp_command_peak_calculations_within_tolerance_omit_dry(self):
        ''' Verifying QOSNP Optical Signal Calculations.

            This test verifies QOSNP peak calculations when the peak is within tolerance.
            Tolerance is 5nm for within tolerance case.

            It will quantify the optical signal of a spectrum generated
            by a fluorescence and a background measurement of the same type.
            First the maximum pixel value is found from searching all the
            available scan and pixel data. If within tolerance of the chosen nominal wavelength,
            this max pixel value is used and averaged
            over a specified number of pixels using the numOfPixels parameter. Else, the nominal
            wavelength is used and the corresponding value averaged in the same way.
            The value is normalised based on the integration time.
            The corresponding background max value is found and normalised.
            The background result is then taken away from the fluorescence result.

            Dry scan is not run and QOSNP set to ignore it. Should not give error.

        '''

        self.disable_led_check()

        self.logging.info(
            '*** Test Start: Verifying QOSNP Optical Signal Calculations - operation PEAK - peak within tolerance, omit and ignore dry scan')

        WAVELENGTH_MIN, WAVELENGTH_MAX, NOMINAL_WAVELENGTH = self.adjust_optical_params()

        self.logging.info('WAVELENGTH MAX, MIN AND NOMINAL WAVE are: {} {} {}'.
                          format(WAVELENGTH_MAX, WAVELENGTH_MIN, NOMINAL_WAVELENGTH))

        wavelengths = self.get_list_of_wavelengths(WAVELENGTH_MIN, WAVELENGTH_MAX)

        self.sleep(MINIMAL_PAUSE)

        self.setup_scans_for_QOSNP_command(WAVELENGTH_MIN, WAVELENGTH_MAX, ignoredryscan=True)

        output = self.run_QOSNP_command(
            within_tolerance=1, nominal_wavelength=NOMINAL_WAVELENGTH, offset=False, ignoredryscan=True)

        dry_uut, wet_uut, int_time, offset, QOSNP_value_uut = self.return_qos_calculations_params(output)

        (peak_wavelength_used, peak_wavelength_calculated,
         dry_test, wet_test, QOSNP_value_test, method) = self.TQOSC.verify_QOSNP_calculations(
            CHANNEL_0, NUM_OF_SPECTRA_PER_POS, int_time, INT_TIME_0, INT_TIME_1, INT_TIME_2,
            WAVELENGTH_MIN, NUM_OF_PIXELS, wavelengths, nominal_wavelength=NOMINAL_WAVELENGTH,
            tolerance=TOLERANCE_DEFAULT)

        self.logging.info('Nominal wavelength is: {}'.format(NOMINAL_WAVELENGTH))
        self.logging.info('Tolerance is: {}'.format(TOLERANCE_DEFAULT))
        self.logging.info('Offset is: {}'.format(offset))
        self.logging.info('Peak Wavelength calculated is: {}'.format(peak_wavelength_calculated))
        self.logging.info('Peak wavelength used is: {}'.format(peak_wavelength_used))
        self.logging.info('Method used is: {}'.format(method))

        assert self.TQOSC.compare_QOSNP_calc_results(
            dry_test=0, wet_test=wet_test, dry_uut=0, wet_uut=wet_uut, QOSNP_value_test=wet_test, QOSNP_value_uut=QOSNP_value_uut), \
            'ERROR: QOSNP Optical Signal calculations do not match.'

        self.logging.info(
            '*** Test Complete: Verifying QOSNP Optical Signal Calculations - operation PEAK - peak within tolerance, omit and ignore dry scan')

    def test_qosnp_command_peak_calculations_outside_tolerance(self):
        ''' Verifying QOSNP Optical Signal Calculations.
        
            This test verifies QOSNP peak calculations when the peak is outside tolerance
            and will therefor use the nominal wavelength to find the peak.
            Tolerance is 0nm for within tolerance case. 
           
            It will quantify the optical signal of a spectrum generated
            by a fluorescence and a background measurement of the same type.
            First the maximum pixel value is found from searching all the 
            available scan and pixel data. If within tolerance of the chosen nominal wavelemgth, 
            this max pixel value is used and averaged
            over a specified number of pixels using the numOfPixels parameter. Else, the nominal
            wavelength is used and the corresponding value averaged in the same way.
            The value is normalised based on the integration time.
            The corresponding background max value is found and normalised.
            The background result is then taken away from the fluorescence result.  
   
        '''
           
        self.disable_led_check()
           
        self.logging.info(
            '*** Test Start: Verifying QOSNP Optical Signal Calculations - operation PEAK - peak outside tolerance.')
        
        WAVELENGTH_MIN, WAVELENGTH_MAX, NOMINAL_WAVELENGTH = self.adjust_optical_params() 
        
        self.logging.info('WAVELENGTH MIN, MAX AND NOMINAL WAVE are: {} {} {}'.format(
            WAVELENGTH_MIN, WAVELENGTH_MAX, NOMINAL_WAVELENGTH))
        
        wavelengths = self.get_list_of_wavelengths(WAVELENGTH_MIN, WAVELENGTH_MAX)
 
        self.sleep(MINIMAL_PAUSE)
        
        self.setup_scans_for_QOSNP_command(WAVELENGTH_MIN, WAVELENGTH_MAX)
         
        output = self.run_QOSNP_command(
            within_tolerance=0, nominal_wavelength=NOMINAL_WAVELENGTH, offset=False)
           
        dry_uut, wet_uut, int_time, offset, QOSNP_value_uut = self.return_qos_calculations_params(output)
        
        (peak_wavelength_used, peak_wavelength_calculated,
         dry_test, wet_test, QOSNP_value_test, method) = self.TQOSC.verify_QOSNP_calculations(
             CHANNEL_0, NUM_OF_SPECTRA_PER_POS, int_time, INT_TIME_0, INT_TIME_1, INT_TIME_2,
             WAVELENGTH_MIN, NUM_OF_PIXELS, wavelengths, nominal_wavelength=NOMINAL_WAVELENGTH, tolerance=TOLERANCE_ZERO)
        
        self.logging.info('Nominal wavelength is: {}'.format(NOMINAL_WAVELENGTH))    
        self.logging.info('Tolerance is: {}'.format(TOLERANCE_ZERO))  
        self.logging.info('Offset is: {}'.format(offset))  
        self.logging.info('Peak Wavelength calculated is: {}'.format(peak_wavelength_calculated))
        self.logging.info('Peak wavelength used is: {}'.format(peak_wavelength_used))
        self.logging.info('Method used is: {}'.format(method))
        
        assert self.TQOSC.compare_QOSNP_calc_results(
            dry_test, wet_test, dry_uut, wet_uut, QOSNP_value_test, QOSNP_value_uut),\
            'ERROR: QOSNP Optical Signal calculations do not match.'
           
        self.logging.info(
            '*** Test Complete: Verifying QOSNP Optical Signal Calculations - operation PEAK - peak outside tolerance.')

    def test_qosnp_command_peak_calculations_with_offset(self):
        ''' Verifying QOSNP Optical Signal Calculations.
            
            It will quantify the optical signal of a spectrum generated
            by a fluorescence and a background measurement of the same type.
            First the maximum pixel value is found from searching all the 
            available scan and pixel data. If within tolerance of the chosen nominal wavelemgth, 
            this max pixel value is used and averaged
            over a specified number of pixels using the numOfPixels parameter. Else, the nominal
            wavelength is used and the corresponding value averaged in the same way.
            The value is normalised based on the integration time.
            The corresponding background max value is found and normalised.
            The background result is then taken away from the fluorescence result.
            
            When an offset is used, the offset is added to the final QOSNP value.
    
        '''
            
        self.disable_led_check()
            
        self.logging.info(
            '*** Test Start: Verifying QOSNP Optical Signal Calculations - operation PEAK - offset.')
         
        WAVELENGTH_MIN, WAVELENGTH_MAX, NOMINAL_WAVELENGTH = self.adjust_optical_params()        
         
        self.logging.info('WAVELENGTH MIN, MAX AND NOMINAL WAVE are: {} {} {}'.format(
            WAVELENGTH_MIN, WAVELENGTH_MAX, NOMINAL_WAVELENGTH))
        
        wavelengths = self.get_list_of_wavelengths(WAVELENGTH_MIN, WAVELENGTH_MAX)
  
        self.sleep(MINIMAL_PAUSE)
        
        self.setup_scans_for_QOSNP_command(WAVELENGTH_MIN, WAVELENGTH_MAX)
          
        output = self.run_QOSNP_command(
            within_tolerance=1, nominal_wavelength=NOMINAL_WAVELENGTH, offset=True)
            
        dry_uut, wet_uut, int_time, offset, QOSNP_value_uut = self.return_qos_calculations_params(output)
              
        (peak_wavelength_used, peak_wavelength_calculated,
         dry_test, wet_test, QOSNP_value_test, method) = self.TQOSC.verify_QOSNP_calculations(
             CHANNEL_0, NUM_OF_SPECTRA_PER_POS, int_time, INT_TIME_0, INT_TIME_1, INT_TIME_2,
             WAVELENGTH_MIN, NUM_OF_PIXELS, wavelengths, nominal_wavelength=NOMINAL_WAVELENGTH, offset=OFFSET_NP)
         
        self.logging.info('Nominal wavelength is: {}'.format(NOMINAL_WAVELENGTH))    
        self.logging.info('Tolerance is: {}'.format(TOLERANCE_ZERO))   
        self.logging.info('Offset is: {}'.format(offset)) 
        self.logging.info('Peak Wavelength calculated is: {}'.format(peak_wavelength_calculated))
        self.logging.info('Peak wavelength used is: {}'.format(peak_wavelength_used))
        self.logging.info('Method used is: {}'.format(method))
         
        assert self.TQOSC.compare_QOSNP_calc_results(
            dry_test, wet_test, dry_uut, wet_uut, QOSNP_value_test, QOSNP_value_uut),\
            'ERROR: QOSNP Optical Signal calculations do not match.'
            
        self.logging.info(
            '*** Test Complete: Verifying QOSNP Optical Signal Calculations - operation PEAK - offset.')

    def test_qosnp_command_operation_peak_for_3_channels(self):
        ''' 
            It will quantify the optical signal of a spectrum generated
            by a fluorescence and a background measurement of the same type.
            First the maximum pixel value is found from searching all the 
            available scan and pixel data. If within tolerance of the chosen nominal wavelemgth, 
            this max pixel value is used and averaged
            over a specified number of pixels using the numOfPixels parameter. Else, the nominal
            wavelength is used and the corresponding value averaged in the same way.
            The value is normalised based on the integration time.
            The corresponding background max value is found and normalised.
            The background result is then taken away from the fluorescence result.  
             
            The QOSNP command is highly dependent on other commands that need to run before it, so in order to test it
            the following API commands are sent to the instrument in this order:
             
            OCCONFIG 1 1900 2700;
            OCCONFIG 2 2700 3500;
            OCCONFIG 3 3500 4100;
            
            SSCPARAM 0 50 2000 52000 2 520 540;
            SSCPARAM 1 25 2000 27000 2 520 540;
            SSCPARAM 2 5 2000 7000 2 520 540;
            
            SPSC 1 0 15 3;
            DELAY 500;
            SPSC 2 0 15 3;
            DELAY 500;
            SPSC 3 0 15 3;
            Turn LEDs ON.
            DELAY 2000;
            SPSC 1 1 15 3;
            DELAY 500;
            SPSC 2 1 15 3;
            DELAY 500;
            SPSC 3 1 15 3;
            DELAY 500;
            
            QOSNP 0 0 1 530 0 5;
            QOSNP 0 0 1 530 0 5;
            QOSNP 0 0 1 530 0 5;
        '''
        
        self.disable_led_check()
         
        self.logging.info(
            '*** Test Start: Verifying QOSNP Optical Signal Calculations - operation PEAK - channels 0, 1 and 2.')

        self.optical_channel_define(CHANNEL_0, LEFT_EDGE_1, RIGHT_EDGE_1)
        self.optical_channel_define(CHANNEL_1, LEFT_EDGE_2, RIGHT_EDGE_2)
        self.optical_channel_define(CHANNEL_2, LEFT_EDGE_3, RIGHT_EDGE_3)

        WAVELENGTH_MIN, WAVELENGTH_MAX, NOMINAL_WAVELENGTH = self.adjust_optical_params()

        self.logging.info('WAVELENGTH MAX, MIN AND NOMINAL WAVE are: {} {} {}'.
                          format(WAVELENGTH_MAX, WAVELENGTH_MIN, NOMINAL_WAVELENGTH))
        
        wavelengths = self.get_list_of_wavelengths(WAVELENGTH_MIN, WAVELENGTH_MAX)
   
        self.sleep(MINIMAL_PAUSE)

        # SSCPARAM

        self.spectrometer_scan_measurement_parameters(
            INDEX_NR_0, INT_TIME_0, DELAY_TIME, EXCITATION_TIME_0, EXCITATION_MODE, WAVELENGTH_MIN, WAVELENGTH_MAX)

        self.spectrometer_scan_measurement_parameters(
            INDEX_NR_1, INT_TIME_1, DELAY_TIME, EXCITATION_TIME_1, EXCITATION_MODE, WAVELENGTH_MIN, WAVELENGTH_MAX)

        self.spectrometer_scan_measurement_parameters(
            INDEX_NR_2, INT_TIME_2, DELAY_TIME, EXCITATION_TIME_2, EXCITATION_MODE, WAVELENGTH_MIN, WAVELENGTH_MAX)
 
        # Three dry scans
 
        self.scan_spectrometer_channel(CHANNEL_0, DRY_SCAN, STEP_SIZE, NUM_OF_SPECTRA_PER_POS)
        self.scan_spectrometer_channel(CHANNEL_1, DRY_SCAN, STEP_SIZE, NUM_OF_SPECTRA_PER_POS)
        self.scan_spectrometer_channel(CHANNEL_2, DRY_SCAN, STEP_SIZE, NUM_OF_SPECTRA_PER_POS)

        #Delay and wet scans

        self.turn_on_led(LED_LOOKUP["LED_0"])

        self.delay()

        self.scan_spectrometer_channel(CHANNEL_0, WET_SCAN, STEP_SIZE, NUM_OF_SPECTRA_PER_POS)
        self.scan_spectrometer_channel(CHANNEL_1, WET_SCAN, STEP_SIZE, NUM_OF_SPECTRA_PER_POS)
        self.scan_spectrometer_channel(CHANNEL_2, WET_SCAN, STEP_SIZE, NUM_OF_SPECTRA_PER_POS)

        #Channel 0
        output = self.quantify_optical_signal_np(
            CHANNEL_0, WAVEBAND_INDEX, NUM_OF_PIXELS, NOMINAL_WAVELENGTH)

        dry_uut, wet_uut, int_time, _, QOSNP_value_uut = self.return_qos_calculations_params(output)

        (_, _,
         dry_test, wet_test, QOSNP_value_test, _) = self.TQOSC.verify_QOSNP_calculations(
             CHANNEL_0, NUM_OF_SPECTRA_PER_POS, int_time, INT_TIME_0, INT_TIME_1, INT_TIME_2,
             WAVELENGTH_MIN, NUM_OF_PIXELS, wavelengths, nominal_wavelength=NOMINAL_WAVELENGTH, tolerance=TOLERANCE_DEFAULT)

        assert self.TQOSC.compare_QOSNP_calc_results(
            dry_test, wet_test, dry_uut, wet_uut, QOSNP_value_test, QOSNP_value_uut),\
            'ERROR: QOSNP Optical Signal calculations do not match.'

        #Channel 1
        output = self.quantify_optical_signal_np(
            CHANNEL_1, WAVEBAND_INDEX, NUM_OF_PIXELS, NOMINAL_WAVELENGTH)

        dry_uut, wet_uut, int_time, _, QOSNP_value_uut = self.return_qos_calculations_params(output)

        (_, _,
         dry_test, wet_test, QOSNP_value_test, _) = self.TQOSC.verify_QOSNP_calculations(
             CHANNEL_1, NUM_OF_SPECTRA_PER_POS, int_time, INT_TIME_0, INT_TIME_1, INT_TIME_2,
             WAVELENGTH_MIN, NUM_OF_PIXELS, wavelengths, nominal_wavelength=NOMINAL_WAVELENGTH, tolerance=TOLERANCE_DEFAULT)

        assert self.TQOSC.compare_QOSNP_calc_results(
            dry_test, wet_test, dry_uut, wet_uut, QOSNP_value_test, QOSNP_value_uut),\
            'ERROR: QOSNP Optical Signal calculations do not match.'

        #Channel 2
        output = self.quantify_optical_signal_np(
            CHANNEL_2, WAVEBAND_INDEX, NUM_OF_PIXELS, NOMINAL_WAVELENGTH)

        dry_uut, wet_uut, int_time, _, QOSNP_value_uut = self.return_qos_calculations_params(output)

        (_, _,
         dry_test, wet_test, QOSNP_value_test, _) = self.TQOSC.verify_QOSNP_calculations(
             CHANNEL_2, NUM_OF_SPECTRA_PER_POS, int_time, INT_TIME_0, INT_TIME_1, INT_TIME_2,
             WAVELENGTH_MIN, NUM_OF_PIXELS, wavelengths, nominal_wavelength=NOMINAL_WAVELENGTH, tolerance=TOLERANCE_DEFAULT)

        assert self.TQOSC.compare_QOSNP_calc_results(
            dry_test, wet_test, dry_uut, wet_uut, QOSNP_value_test, QOSNP_value_uut),\
            'ERROR: QOSNP Optical Signal calculations do not match.'

        assert self.calculate_average_of_signal(CHANNELS_BITFIELD_AOS, CHANNEL_AOS, WAVEBAND_INDEX)

        assert not self.calculate_average_of_signal_error_aos(CHANNELS_BITFIELD_AOS, CHANNEL_AOS, WAVEBAND_INDEX_AOS)

        self.logging.info(
            '*** Test Complete: Testing multiple calls of QOS command - channels 0, 1 and 2.')
