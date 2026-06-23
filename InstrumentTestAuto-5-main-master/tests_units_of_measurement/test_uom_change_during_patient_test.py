from __future__ import absolute_import

from framework.config.ui_strings import UI_STRINGS
from framework.immuno.base_test_ddimer import BaseTestDDimer
from framework.immuno.immuno_constants import DDIMER_HEADER_FILE
from framework.page_objects.errors.error061_uom import cancel_button_061_error

DDIMER_1000743_FILE0 = 'ddimer_binaries/DDimer_1000743_uom_v2_all_units_displayed_file0.bin'
DDIMER_1000743_FILE = 'ddimer_binaries/DDimer_1000743_uom_v2_all_units_displayed.bin'
DDIMER_UNITS_BASE = 'ddimer_binaries/DDimer_1000243_UOM_mock.bin'
BASE_LOT_NUMBER = '1000243.LCF'

class TestUomLotFileInstallation(BaseTestDDimer):

    def setup(self):
        '''Always run at the start of each test'''
        self.setup_class()
        super(TestUomLotFileInstallation, self).setup()

    @classmethod
    def teardown_class(cls):
        pass  # the normal teardown procedure will be performed for every test

    def teardown(self):
        """ Delete lot files from instrument.
        """
        super(TestUomLotFileInstallation, self).teardown_class()

    def uom_setup_with_patient_user_setup(self,
                                          log_in=True,
                                          home_screen=True,
                                          patient_id=None,
                                          first_name=None,
                                          last_name=None):

        if log_in:
            self.do_login_user()

        if home_screen:
            self._select_patient_test_from_home_screen()

        self._add_patient_details(patient_id, first_name, last_name)

        self._wait_for_insert_strip_screen()

        self._open_the_door()

        self._insert_a_strip(UI_STRINGS.ADD_LOT_MODAL)

    def uom_read_calibration_lot_file(self):
        _serOut = bytearray()
        self.sleep(1.5)

        self.touch_ui_object(self.po.popups.manual_install_button)

        _serOut = self.wait_for_serial_output("SCH_NFC_READ_TAG_RESPONSE", test_step=True)

        return _serOut


    def test_uom_change_during_patient_test(self):
        '''
        Given a UoM table exists on the instrument for the assay type
        When the user attempts to load a new lot file for the same assay type during a patient test
        And that LCF will cause a significant change to the UOm table
        Then the instrument shows an error message and aborts the test

        Note: the error message will be telling the user to contact the admin for installation

        '''
        self.logging.info('Test Start: LCF load during patient test that updates UoM table')

        # Install an LCF for DDimer
        assert self.overwrite_and_program_new_lot_file(DDIMER_HEADER_FILE,
                                                       DDIMER_UNITS_BASE), 'Error programming new tag.'
        self.settings_install_lcf(assay_first_load=False)

        # Verify the LCF is installed
        lot_list = self.wait_for_serial_output(wait_for_value="TYPE:file, STATUS:OK_STATUS",
                                               wrapped_command="file dir lot", test_step=False)
        assert BASE_LOT_NUMBER in lot_list, "Lot file {} has not been found in lot dir".format(BASE_LOT_NUMBER)

        # Overwrite tag with second LCF
        assert self.overwrite_and_program_new_lot_file(DDIMER_1000743_FILE0,
                                                       DDIMER_1000743_FILE), 'Error programming new tag.'

        # DDimer strip with a different lot number
        self.override_strip_barcode(lot_number='1000743')

        # Start a patient test
        self.uom_setup_with_patient_user_setup()

        # Load DDimer LCF with UOM changes - error is displayed
        ncf_rsp = self.uom_read_calibration_lot_file().replace('\r', '').replace('\n', '')

        # Confirm test is aborted
        self.wait_for_serial_output("SCH Test Aborted", test_step=True)
        self.wait_for_serial_output(UI_STRINGS.UNITS_CHANGE_GUI, test_step=True, timeout=15)
        self.touch_ui_object(cancel_button_061_error)

        assert 'supported, significant change: 1, update table: 1' in ncf_rsp, "FAIL: UOM significant change string not found"

        self.logging.info('Test End: LCF load during patient test that updates UoM table')
