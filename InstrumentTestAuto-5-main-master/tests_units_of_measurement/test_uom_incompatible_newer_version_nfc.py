from __future__ import absolute_import
from framework.assay_general.UOM_Table import UnitOfMeasureTable
from framework.immuno.base_test_ddimer import BaseTestDDimer

DDIMER_INCOMPAT_LOAD = 'ddimer_binaries/DDimer_1000143_uom_v3.bin'
DDIMER_INCOMPAT_LOAD0 = 'ddimer_binaries/DDimer_1000143_uom_v3_file0.bin'

DDIMER_1000843_FILE = 'ddimer_binaries/DDimer_1000843.bin'
DDIMER_1000843_FILE0 = 'ddimer_binaries/DDimer_1000843_file0.bin'

DDIMER_1000843 = '1000843.LCF'
INCOMPAT_LOAD_LOT_NUNBER = '1000143.LCF'

class TestUomLotFileIncompatibleNewerVersion(BaseTestDDimer):

    def setup(self):
        '''Always run at the start of each test'''
        self.setup_class()
        super(TestUomLotFileIncompatibleNewerVersion, self).setup()

    @classmethod
    def teardown_class(cls):
        pass  # the normal teardown procedure will be performed for every test

    def teardown(self):
        """ Delete lot files from instrument.
        """
        super(TestUomLotFileIncompatibleNewerVersion, self).teardown_class()


    def test_incompatible_newer_version_nfc(self):
        '''
        V5P2-SYSVRF-15953
        Given a lot file with a newer version of UOM information than is currently on the instrument
        When the user attempts to load the LCF using NFC from the settings menu
        Then the instrument saves the LCF and warns the user

        '''
        self.logging.info('Test Start: Incompatible newer version load via NFC')

        # Carry out a settings install for DDimer LCF 2 (LCF 1 with changes UOM table and a UOM version lower than LCF1) check for warning message
        # Verify LCF 1 and 2 are installed
        # Verify UOM table has been updated

        # Carry out a settings install for DDimer LCF 1
        assert self.overwrite_and_program_new_lot_file(DDIMER_1000843_FILE0,
                                                       DDIMER_1000843_FILE), 'Error programming new tag.'
        self.settings_install_lcf(assay_first_load=False)

        # Verify the LCF is installed
        lot_list = self.wait_for_serial_output(wait_for_value="TYPE:file, STATUS:OK_STATUS",
                                               wrapped_command="file dir lot", test_step=False)
        assert DDIMER_1000843 in lot_list, "Lot file {} has not been found in lot dir".format(DDIMER_1000843)

        # Read UOM table
        uom_table_before = UnitOfMeasureTable.uom_table_list_all()
        # Carry out a settings install for DDimer LCF 2 (LCF 1 with changes to the LCF outside of the UOM table)
        assert self.overwrite_and_program_new_lot_file(DDIMER_INCOMPAT_LOAD0,
                                                       DDIMER_INCOMPAT_LOAD), 'Error programming new tag.'
        self.demand_load_lcf_with_warning()

        # Verify LCF 1 and 2 are installed
        lot_list = self.wait_for_serial_output(wait_for_value="TYPE:file, STATUS:OK_STATUS",
                                               wrapped_command="file dir lot", test_step=False)
        assert DDIMER_1000843 in lot_list, "Lot file {} has not been found in lot dir".format(DDIMER_1000843)
        assert INCOMPAT_LOAD_LOT_NUNBER in lot_list, "Lot file {} has not been found in lot dir".format(
            INCOMPAT_LOAD_LOT_NUNBER)

        # Verify UOM table has been updated
        uom_table_after = UnitOfMeasureTable.uom_table_list_all()
        assert uom_table_after != uom_table_before, "UOM table hasn't changed"

        self.logging.info('Test End: Incompatible newer version load via NFC')

