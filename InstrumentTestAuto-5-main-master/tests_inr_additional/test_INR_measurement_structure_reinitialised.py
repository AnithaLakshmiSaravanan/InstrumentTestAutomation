'''
Created on 24th March 2020

@author: LM

Test for the verification fo SRS-4511:  Before starting a test, the software shall re-initialise the measured data 
structure - requires new test command to be added to return required data.

'''

from __future__ import absolute_import
from __future__ import print_function

from framework.config.ui_strings import UI_STRINGS
from framework.test.nottest import nottest
from framework.assay_general.constants import (WHOLE_BLOOD_FILTER, PRINT_MEAS_PARAMS_STATUS_OK_INDICATOR,
                                               ANIM_MIN_WAIT)
from framework.application import application
from framework.inr.base_test_inr import BaseTestInr
from framework.inr.inr_constants import (DIGIPOT_VALUES, LOWER_INR_TIMES, LED_INITIAL_DROP)


class TestInrMeasStruct(BaseTestInr):

    def inr_setup_no_patient_SRS_4511(self, log_in=True,
                             home_screen=True,
                             scan_lot_file=True,
                             initial_drop=True):
        print_meas_params=self.inr_setup_with_patient_details_SRS_4511(log_in=log_in,
                                            home_screen=home_screen,
                                            scan_lot_file=scan_lot_file,
                                            initial_drop=initial_drop)
        return print_meas_params


    @nottest
    def _select_test_sample_type_SRS_4511(self, use_plasma):
        self.wait_for_serial_output(UI_STRINGS.SELECT_SAMPLE_TYPE_SCREEN, test_step=True)
        
        cmd=application.ins_print_meas_params()
        printed_meas_params=self.wait_for_serial_output(wait_for_value=PRINT_MEAS_PARAMS_STATUS_OK_INDICATOR,  wrapped_command=cmd)
        
        if use_plasma:
            self.touch_ui_object(self.po.popups.select_plasma)
        else:
            self.touch_ui_object(self.po.popups.select_fingerstick)

        # confirm selection
        self.sleep(ANIM_MIN_WAIT)
        self.touch_ui_object(self.po.popups.confirm_button)
        
        return printed_meas_params
    
    
    def inr_setup_with_patient_details_no_fluid_move_SRS_4511(self,
                                                     log_in=True,
                                                     home_screen=True,
                                                     scan_lot_file=True,
                                                     patient_id=None,
                                                     first_name=None,
                                                     last_name=None,
                                                     use_plasma=False,
                                                     initial_drop=True):

        printed_meas_params=self.inr_setup_with_patient_user_setup_SRS_4511(log_in, home_screen, scan_lot_file,
                                               patient_id, first_name, last_name,
                                               use_plasma)

        self.self_check_before_inr()

        # Make sure LED is off before adding sample.
        self._turn_off_led_after_edge_detect()

        self._add_sample()

        self._close_the_door()

        self._wait_for_spectro_scan_indication()

        # For a normal light profile an initial drop is needed
        # For a flat beginning of the light profile no initial drop is needed.
        if initial_drop:
            self._turn_on_led_for_edge_detect(LED_INITIAL_DROP)

        self.sleep(0.4)

        self._wait_for_fluid_move_indication()

        self._move_fluid_to_position_1()
            
        return printed_meas_params
    
    def inr_setup_with_patient_user_setup_SRS_4511(self,
                                          log_in=True,
                                          home_screen=True,
                                          scan_lot_file=True,
                                          patient_id=None,
                                          first_name=None,
                                          last_name=None,
                                          use_plasma=False):

        # Log in
        if log_in:
            self.do_login_user()

        # Select test
        if home_screen:
            self._select_patient_test_from_home_screen()
        
        # Add No patient details
        self._add_patient_details(patient_id, first_name, last_name)
        
        self._open_door_and_insert_strip(scan_lot_file=scan_lot_file)
        
        self._turn_on_led_for_edge_detect()
        
        # select sample type
        printed_meas_params= self._select_test_sample_type_SRS_4511(use_plasma)
        
        return printed_meas_params
    
    def inr_setup_with_patient_details_SRS_4511(self,
                                       log_in=True,
                                       home_screen=True,
                                       scan_lot_file=True,
                                       patient_id=None,
                                       first_name=None,
                                       last_name=None,
                                       use_plasma=False,
                                       initial_drop=True):

        print_meas_params=self.inr_setup_with_patient_details_no_fluid_move_SRS_4511(log_in=log_in,
                                                          home_screen=home_screen,
                                                          scan_lot_file=scan_lot_file,
                                                          patient_id=patient_id,
                                                          first_name=first_name,
                                                          last_name=last_name,
                                                          use_plasma=use_plasma,
                                                          initial_drop=initial_drop)

        # This is the 2nd mov after fluid is already at pos 1
        self._move_fluid_to_position_2()
        
        return print_meas_params
        
    def run_INR_and_get_meas_params(self, log_in=True, scan_lot_file=True):
        meas_params={}
        printed_meas_params=self.inr_setup_no_patient_SRS_4511(log_in=log_in, scan_lot_file=scan_lot_file)
        
        self.run_inr_sequence_with_ohct(
            DIGIPOT_VALUES, LOWER_INR_TIMES, WHOLE_BLOOD_FILTER)
 
        self.complete_to_end() 
        
        for line in printed_meas_params.split("\n"):
            if "=" in line:
                param,param_value=line.split(" = ")
                meas_params.update({str(param) : str(param_value).replace('\r','')})
                
        return meas_params
    
    def get_meas_params(self, print_params=False, dict_name=None):
        
        meas_params={}
        cmd=application.ins_print_meas_params()
        printed_meas_params=self.wait_for_serial_output(wait_for_value=PRINT_MEAS_PARAMS_STATUS_OK_INDICATOR,  wrapped_command=cmd)
        
        for line in printed_meas_params.split("\n"):
            if "=" in line:
                param,param_value=line.split(" = ")
                meas_params.update({str(param) : str(param_value).replace('\r','')})
                
        if print_params==True and dict_name!=None:
            self.logging.info('==============================================')
            self.logging.info('This is the meas parrams structure {}'.format(dict_name))
            for i in meas_params:
                print(i, meas_params[i])
                
            self.logging.info('==============================================')
                
        return meas_params
    
    def verify_meas_params_update (self, meas_params_initial, meas_params_after_test, meas_params_reinitialised_second_test, 
                                   print_params=False ):
        
        meas_params_updated_after_test=False
        meas_params_initialised_at_test_start=False
        meas_params_correctly_updated=False
            
        if meas_params_initial !={} and meas_params_after_test != {} and meas_params_reinitialised_second_test !={}:
            
            diff_after_test = [k for k in meas_params_after_test if meas_params_after_test[k] != meas_params_initial[k]]

            if diff_after_test != []:
                meas_params_updated_after_test=True

            elif print_params==True:
                
                self.logging.info('======================================================================')
                self.logging.info('This is the measurement parameters that got updated after the INR test')
                for item in diff_after_test:
                    self.logging.info( item +' : '+ meas_params_initial[item] + ' -> ' + meas_params_after_test[item] +'\n')
                self.logging.info('======================================================================')
     
            diff_after_reinitialisation_second_test = [k for k in meas_params_reinitialised_second_test\
                                                        if meas_params_reinitialised_second_test[k] != meas_params_initial[k]]
            if diff_after_reinitialisation_second_test == []:
                meas_params_initialised_at_test_start=True
                self.logging.info('Measurement structure updated during test')
                
            else: 
                for item in diff_after_reinitialisation_second_test:
                    msg= item +' : '+ meas_params_initial[item] + ' -> ' +\
                                         meas_params_reinitialised_second_test[item] +'\n'
                    self.logging.info (msg)
            
            if meas_params_updated_after_test==True and meas_params_initialised_at_test_start==True:
                meas_params_correctly_updated=True
                self.logging.info('Measurement structure re-initialised at test start')
                    
        return meas_params_correctly_updated

    def test_INR_Meas_Struct(self):
        '''INR simulated system test.

        This test steps through the INR process till completion of the assay as per document S-RD-DOUT-00141.
        It also verifies that the measuremnt structure is re-initialised at the beginning of a test.

        The Test requires an instrumented device and strip.

        The strip detect sample detect and fluid detect points are controlled
        via the Pi breakout, the Strip used has a scanned image of the strip
        for edge detect and a barcode for the read.

        The UI is driven via the console touch command.

        This test could be read as::
            When a  patient test has run
            Then the measurement structure is adequetely populated
            When a new patient test is started
            Then the measurements structures are re initialised
    
        .. note:: This test does not validate the actual result


        '''
        
        self.logging.info(
            '*** Test Start: INR simulated system test - Measurement Structure initialised.')

        #Step 1 Run INR test - get intial meas params  
        meas_params_initial=self.run_INR_and_get_meas_params(log_in=True, scan_lot_file=True)
                
        # Step 2 - Get end of test meas params 
        meas_params_after_test=self.get_meas_params()
    
        # Step 3 - Get meas params at the start of the second INR test
        meas_params_reinitialised_second_test=self.run_INR_and_get_meas_params(log_in=False, scan_lot_file=False)

        # Step 4 - Verify meas params are updated at the end of the test
        
        error_message='There is an error with the update of the measurement parameters structure'
           
        assert self.verify_meas_params_update(meas_params_initial, meas_params_after_test, \
                                              meas_params_reinitialised_second_test), '{}'.format(error_message)
        
        self.logging.info('Test Completed:  INR simulated system test - Measurement Structure initialised')
