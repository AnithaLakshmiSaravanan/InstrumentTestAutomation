'''
Created on 12 March 2019

@author: TP

'''

from __future__ import absolute_import
from framework.assay_general.constants import WHOLE_BLOOD_FILTER
from framework.inr.base_test_inr import BaseTestInr
from framework.inr.inr_constants import (DIGIPOT_VALUES, LOWER_INR_TIMES)


class TestInrLotCalFileInstall(BaseTestInr):


    def test_INR_lot_installed_from_filesystem(self):
        '''INR Simulated Test, lotfile appropriately fetched from filesystem

        This test steps through the INR process to the point of
        getting a result on screen.

        The Test requires an instrumented device and strip.

        The strip detect sample detect and fluid detect points are controlled
        via the Pi breakout, the Strip used has a scanned image of the strip
        for edge detect and a barcode for the read.

        The UI is driven via the console touch command.

        This test could be read as::
            Given that no LOT file is saved
            Then the instrument asks to 
            manually install a LOT file
            and runs a successful INR test
            Then an appropriate INR result is displayed
            
            Given that the UUT is ready to measure INR again
            and the LOT file has not been deleted
            Then the instrument fetches the LOT file
            from the file system of the instrument
            and runs a successful INR test
            Then an appropriate INR result is displayed 

        .. note:: This test does not validate the actual result it merely
                  registers that a result was returned.


        '''
        self.log_start('test_INR_low_smoke')
        self.logging.info(
            '*** Test Start: Verify LOT calibration file is manually installed and fetched from file system')

        self.inr_setup_no_patient()

        verdict = self.run_inr_sequence_with_ohct(
            DIGIPOT_VALUES, LOWER_INR_TIMES, WHOLE_BLOOD_FILTER)
        
        self.complete_to_end()

        assert verdict, 'INR failed to generate result'
        
        self.sleep(5)
        
        self.inr_setup_no_patient_no_login_lotfile_not_deleted()
        
        verdict = self.run_inr_sequence_with_ohct(
            DIGIPOT_VALUES, LOWER_INR_TIMES, WHOLE_BLOOD_FILTER)
        
        self.complete_to_end()

        assert verdict, 'INR failed to generate result'

        self.logging.info(
            '*** Test Complete: Verify LOT calibration file is manually installed and fetched from file system')
