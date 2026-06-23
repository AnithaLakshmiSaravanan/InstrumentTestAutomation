'''
Testing unit of measurement installation

@Author: DKN

'''

from __future__ import absolute_import

from framework.assay_general.UOM_Table import UnitOfMeasureTable
from framework.config.ui_strings import UI_STRINGS
from framework.immuno.base_test_ddimer import BaseTestDDimer
from framework.immuno.immuno_constants import DDIMER_HEADER_FILE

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

        _serOut = self.wait_for_serial_output("SCH NFC tag found", test_step=True)

        return _serOut


    def test_uom_install_fresh_assay_during_patient_test(self):
        '''
        V5P2-SSYSVRF-16056
        Given a UoM table entry does not exist on the instrument for the assay type
        When the user attempts to load a lot file for the assay type during a patient test
        Then the instrument shows saves the LCF and continues the test
        '''
        self.logging.info('Test Start: LCF load during patient test: new assay')

        #Install an LCF for DDimer
        assert self.overwrite_and_program_new_lot_file(DDIMER_HEADER_FILE,
                                                       DDIMER_UNITS_BASE), 'Error programming new tag.'
        
        uom_table_at_test_start = UnitOfMeasureTable.uom_table_list_all()
        
        #Start a patient test, read the NCF tag and progess with the test
        self.uom_setup_with_patient_user_setup()

        #Load DDimer LCF with UOM changes - error is displayed
        ncf_rsp = self.uom_read_calibration_lot_file().replace('\r', '').replace('\n', '')
        self.wait_for_serial_output(UI_STRINGS.SELECT_SAMPLE_TYPE_SCREEN, True)

        uom_table_after_load = UnitOfMeasureTable.uom_table_list_all()
         
        assert 'UoM Compatibility Check: lot 1000243 compatible' in ncf_rsp, "FAIL: UOM compatible string not found"
        assert uom_table_after_load != uom_table_at_test_start, "FAIL: UOM table has not changed"
        assert '"assayName": "D-Dimer",' in uom_table_after_load, "FAIL: DDimer entry not found in UOM table"

        #Verify the LCF is installed
        lot_list = self.wait_for_serial_output(wait_for_value="TYPE:file, STATUS:OK_STATUS", wrapped_command="file dir lot", test_step=False)
        assert BASE_LOT_NUMBER in lot_list, "Lot file {} has not been found in lot dir".format(BASE_LOT_NUMBER)

        self.logging.info('Test End: LCF load during patient test: new assay')

        #cancel test after successful LCF install via
        self.touch_ui_object(self.po.settings_po.uom_cancel_test_button)


