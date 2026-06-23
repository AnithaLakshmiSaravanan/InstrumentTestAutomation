from __future__ import absolute_import
from framework.assay_general.Lot_File import LotFileFromDevice
from framework.assay_general.UOM_Table import UnitOfMeasureTable
from framework.config.ui_strings import UI_STRINGS
from framework.immuno.base_test_ddimer import BaseTestDDimer
from framework.immuno.immuno_constants import DDIMER_HEADER_FILE

NEWER_OLDER_FILE_LOT_NUMBER = '1000243.LCF'
DDIMER_NEWER_FILE = 'ddimer_binaries/DDimer_1000243_UOM_mock.bin'
DDIMER_OLDER_FILE = 'ddimer_binaries/DDimer_1000243_2025_expire.bin'


class TestUomLotFileInstallationNoOverwriteNFC(BaseTestDDimer):

    def setup(self):
        '''Always run at the start of each test'''
        self.setup_class()
        super(TestUomLotFileInstallationNoOverwriteNFC, self).setup()

    @classmethod
    def teardown_class(cls):
        pass  # the normal teardown procedure will be performed for every test

    def teardown(self):
        """ Delete lot files from instrument.
        """
        super(TestUomLotFileInstallationNoOverwriteNFC, self).teardown_class()


    def test_uom_nfc_doesnt_overwrite_existing_lcf(self):
        '''
        V5P2-SYSVRF-15970
        Given an LCF is installed on the instrument
        When the user attempts to install a new LCF for the same lot via NFC
        Then the existing LCF is not overwritten


        Lumira may have updated an existing batch of the lot files through the USB upgrades, potentially due to an extension to the units of measure for that assay. For this reason, we don't allow customers/users to
        overwrite already-updated lot files from GUI or from the test flow if they end up using any older (unexpired) lot RF tag they have for the same assay type.
        '''

        self.logging.info('Test Start: Existing LCF not overwritten via NFC')

        # Carry out a settings install for LCF 1
        assert self.overwrite_and_program_new_lot_file(DDIMER_HEADER_FILE,
                                                       DDIMER_NEWER_FILE), 'Error programming new tag.'
        self.settings_install_lcf(assay_first_load=False)

        # Verify the LCF is installed
        lot_list = self.wait_for_serial_output(wait_for_value="TYPE:file, STATUS:OK_STATUS",
                                               wrapped_command="file dir lot", test_step=False)
        assert NEWER_OLDER_FILE_LOT_NUMBER in lot_list, "Lot file {} has not been found in lot dir".format(
            NEWER_OLDER_FILE_LOT_NUMBER)

        # Read UOM table
        uom_table_before = UnitOfMeasureTable.uom_table_list_all()

        lotfile = LotFileFromDevice()
        lotfile.read_lot_file(wrapped_command="file lfopen 1000243")
        expiry_date_before = lotfile.expiry_date.date()
        self.logging.info('Expiry date after first load: {}'.format(expiry_date_before))

        # Carry out a settings install for LCF 2
        assert self.overwrite_and_program_new_lot_file(DDIMER_HEADER_FILE,
                                                       DDIMER_OLDER_FILE), 'Error programming new tag.'

        self.settings_install_lcf_with_error(expected_error=UI_STRINGS.LOT_ALREADY_INSTALLED, is_test_step=True)

        # Verify LCF 1 and 2 are installed
        lot_list = self.wait_for_serial_output(wait_for_value="TYPE:file, STATUS:OK_STATUS",
                                               wrapped_command="file dir lot", test_step=False)
        assert NEWER_OLDER_FILE_LOT_NUMBER in lot_list, "Lot file {} has not been found in lot dir".format(
            NEWER_OLDER_FILE_LOT_NUMBER)

        lotfile.read_lot_file(wrapped_command="file lfopen 1000243")
        expiry_date_after = lotfile.expiry_date.date()
        self.logging.info('Expiry date after second load: {}'.format(expiry_date_after))

        # Verify UOM table has been updated
        uom_table_after = UnitOfMeasureTable.uom_table_list_all()

        assert expiry_date_after == expiry_date_before, "Expiry date has changed"
        assert uom_table_after == uom_table_before, "UOM table has changed"

        self.logging.info('Test End: Existing LCF not overwritten via NFC')

