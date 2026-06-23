"""
Testing the Internal Temperature handling.

Created on 13 Mar 2019

@author: Dan Hagon
"""

from __future__ import absolute_import

from framework.assay_general.constants import (GENERAL_USER_PWD, WHOLE_BLOOD_FILTER)
from framework.config.ui_strings import UI_STRINGS
from framework.inr.base_test_inr import BaseTestInr
from framework.inr.inr_constants import (DIGIPOT_VALUES, LOWER_INR_TIMES, INR_HEADER_FILE)
from framework.page_objects.errors.error033_temperature_error import ok_button_error033

# <editor-fold desc="Globals">

# Line number of docstring that contains summary.
SUMMARY_LINE_NUM = 0


# File names of lot and script files.
LOT_FILE_20_DEGREES = "inr_binaries/assay_processing_lcfs/Master_INR_1000243_20_deg_max_ambient.lct"

# </editor-fold>


class TestInternalTemperature(BaseTestInr):
    r"""Tests of internal temperature.

    POC-4527

    Details of Lot file format are given in:

    X:\Projects\Freya\docs\DHF\DHF (WIP)\WIP - 03 - Design Output\WIP - 04 - Software Design\WIP Archive\WIPs for 8256 0535\WIP12

    The ambient temperature parts of the lot file format are described in section 7.3.

    Lot files can be modified with the Lot File Generator Program: X:\Projects\Freya\Software\Testing\LotFileGenerator
    or X:\Projects\Freya\Software\WorkArea_GL\PeterC_V2b_supportFilesAndExe\LotCalGenerator - 1.2.2.b - 08.04.19 - 12.50\Publish

    Within the program load a generic lot file with sensible defaults and modify the following value to create test
    cases:

    Parametric Information > Test Identification Parameters > Maximum Ambient Temperature

    Note that the Lot file needs to be correctly signed and must use the correct number to correspond to the strip.

    For instance if the strip number is 1000243203224 the lot file should be 1000243.

    Also the sequence of applying a lot file from the NFC tag is different from manually uploading the Lot file. In
    particular, when a Lot file is read from an NFC tag a SHA-256 hash is computed automatically and appended. This hash
    is missing from the manually uploaded file so must be added manually. Further details can be found in:

    X:\Projects\Freya\docs\DHF\DHF (Design History File)\03 - Design Output\04 - Software Design\8256 1123a Lot File Encryption and Authentication Design Description.docx

    """

    @classmethod
    def setup_class(cls):
        pass  # The normal setup procedure will be performed for every test
    
    @classmethod
    def teardown_class(cls):
        pass  # the normal teardown procedure will be performed for every test
    
    
    def setup(self):
        """ Setup lot files on instrument.
        We use the same script file in each case. Need to paused between sending each file to ensure the operation is
        complete.
        """
        super(TestInternalTemperature, self).setup_class()
        super(TestInternalTemperature, self).setup()
            

    def teardown(self):
        """ Delete lot files from instrument.
        """
        super(TestInternalTemperature, self).teardown_class()
        

    def test_max_internal_temperature_below_room(self):
        """ Test instrument reports error if room temperature is above maximum ambient specified in lot file.

        TC-366 steps 1-18.

        Apply Lot file with maximum temperature set to 20 deg C, essentially below room temperature.

        If the internal temperature of the instrument falls outside the boundary indicated in the lotfile during a
        patient test, than the test is aborted and error is displayed (Error 003). When the error is acknowledged by the
        user, the instrument prompts the user to open the door, remove the strip and close the door. Then it returns to
        the home screen.
        """

        # Copy the appropriate Lot file from those available.
        # Copy the appropriate Lot file from those available.
        assert self.overwrite_and_program_new_lot_file(lct_file_path=LOT_FILE_20_DEGREES),\
        'Error programming new tag.'
        self.power_on_uut()

        self.logging.info("***Test Start : {}\n".format(
            self.test_max_internal_temperature_below_room.__doc__.splitlines()[SUMMARY_LINE_NUM]))

        # Steps 2-6.
        self.do_login(GENERAL_USER_PWD)

        # Steps 7-15.
        self.inr_setup_with_patient_user_setup(log_in=False,
                                               home_screen=True,
                                               scan_lot_file=True,
                                               patient_id=None,
                                               first_name=None,
                                               last_name=None,
                                               # Corresponds to "Capillary Blood".
                                               use_plasma=False)
        
        self._wait_for_ambient_temperature_error()

        self.wait_for_serial_output(
            UI_STRINGS.TEMPERATURE_ERROR_SCREEN,
            timeout=35,
            test_step=True
        )

        self.touch_ui_object(ok_button_error033, timeout=10)

        # Steps 17-18.
        self._remove_a_strip()
        self._close_the_door()

        self.logging.info("***Test End : {}\n".format(
            self.test_max_internal_temperature_below_room.__doc__.splitlines()[SUMMARY_LINE_NUM]))
        

    def test_max_internal_temperature_above_room(self):
        """ Test instrument does not report error if room temperature is below maximum ambient specified in lot file.

        TC-366 steps 23-48.

        Apply Lot file with maximum temperature set to 42 deg C, above room temperature.

        When the internal ambient temperature falls within the accepted temperature range, the test progresses till
        successful completion.
        """

        self.log_start('test_max_internal_temperature_above_room')

        self.logging.info("***Test Start : {}\n".format(
            self.test_max_internal_temperature_above_room.__doc__.splitlines()[SUMMARY_LINE_NUM]))

        # Steps 23-40. Based on test_INR_low_smoke()
        self.inr_setup_no_patient()

        verdict = self.run_inr_sequence_with_ohct(
            DIGIPOT_VALUES, LOWER_INR_TIMES, WHOLE_BLOOD_FILTER)

        # This includes steps 41-45.
        self.complete_to_end()

        # Step 41.
        # Note: this test does not validate the actual result it merely registers that a result was returned.
        assert verdict, 'INR failed to generate result'

        self.logging.info("***Test End : {}\n".format(
            self.test_max_internal_temperature_above_room.__doc__.splitlines()[SUMMARY_LINE_NUM]))
