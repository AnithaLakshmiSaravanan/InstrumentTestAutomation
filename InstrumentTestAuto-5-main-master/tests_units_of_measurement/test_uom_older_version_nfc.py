from __future__ import absolute_import
from framework.assay_general.UOM_Table import UnitOfMeasureTable
from framework.immuno.base_test_ddimer import BaseTestDDimer

DDIMER_OLDER_LCT = 'ddimer_binaries/DDimer_1000543_uom_v2_all_units_displayed.bin'
DDIMER_OLDER_LCT0 = 'ddimer_binaries/DDimer_1000543_uom_v2_all_units_displayed_file0.bin'

DDIMER_INCOMPAT_LOAD = 'ddimer_binaries/DDimer_1000143_uom_v3.bin'
DDIMER_INCOMPAT_LOAD0 = 'ddimer_binaries/DDimer_1000143_uom_v3_file0.bin'

INCOMPAT_LOAD_LOT_NUNBER = '1000143.LCF'
OLDER_LOT_FILE_NUMBER = '1000543.LCF'


class TestUomLotFileInstallationOlderVersion(BaseTestDDimer):

    def setup(self):
        '''Always run at the start of each test'''
        self.setup_class()
        super(TestUomLotFileInstallationOlderVersion, self).setup()

    @classmethod
    def teardown_class(cls):
        pass  # the normal teardown procedure will be performed for every test

    def teardown(self):
        """ Delete lot files from instrument.
        """
        super(TestUomLotFileInstallationOlderVersion, self).teardown_class()

    def test_older_version_nfc(self):
        '''
        V5P2-SYSVRF-15954
        Given a lot file with a older version of UOM information than is currently on the instrument
        When the user attempts to load the LCF using NFC from the settings menu
        Then the instrument saves the LCF without updating the stored informaton


        This is to allow continuing with the latest information stored in the local settings related to units of measure while allowing older lot files to be installed.
        If the older lot file is having significantly different (or incompatible) units with the current unit settings at the time of the test, the test will be terminated as per V5P2-SSYSREQ-22271

        Try this
        '''
        self.logging.info('Test Start: Older version load via NFC')

        # Carry out a settings install for first LCF
        assert self.overwrite_and_program_new_lot_file(DDIMER_INCOMPAT_LOAD0,
                                                       DDIMER_INCOMPAT_LOAD), 'Error programming new tag.'
        self.settings_install_lcf(assay_first_load=False)

        # Verify the LCF is installed
        lot_list = self.wait_for_serial_output(wait_for_value="TYPE:file, STATUS:OK_STATUS",
                                               wrapped_command="file dir lot", test_step=False)
        assert INCOMPAT_LOAD_LOT_NUNBER in lot_list, "Lot file {} has not been found in lot dir".format(
            INCOMPAT_LOAD_LOT_NUNBER)

        # Read UOM table
        uom_table_before = UnitOfMeasureTable.uom_table_list_all()

        # Carry out a settings install for second LCF
        assert self.overwrite_and_program_new_lot_file(DDIMER_OLDER_LCT0,
                                                       DDIMER_OLDER_LCT), 'Error programming new tag.'

        self.settings_install_lcf()

        # Verify LCF 1 and 2 are installed
        lot_list = self.wait_for_serial_output(wait_for_value="TYPE:file, STATUS:OK_STATUS",
                                               wrapped_command="file dir lot", test_step=False)
        assert OLDER_LOT_FILE_NUMBER in lot_list, "Lot file {} has not been found in lot dir".format(
            OLDER_LOT_FILE_NUMBER)
        assert INCOMPAT_LOAD_LOT_NUNBER in lot_list, "Lot file {} has not been found in lot dir".format(
            INCOMPAT_LOAD_LOT_NUNBER)

        # Verify UOM table has been updated
        uom_table_after = UnitOfMeasureTable.uom_table_list_all()
        assert uom_table_after == uom_table_before, "UOM table has changed"
        self.logging.info('Test End: Older version load via NFC')
