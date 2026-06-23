from __future__ import absolute_import
from framework.assay_general.UOM_Table import UnitOfMeasureTable
from framework.immuno.base_test_ddimer import BaseTestDDimer
from framework.immuno.immuno_constants import DDIMER_HEADER_FILE

DDIMER_UNITS_BASE = 'ddimer_binaries/DDimer_1000243_UOM_mock.bin'
BASE_LOT_NUMBER = '1000243.LCF'


class TestUomLotFileInstallation(BaseTestDDimer):

    def setup(self):
        """Always run at the start of each test"""
        self.setup_class()
        super(TestUomLotFileInstallation, self).setup()

    @classmethod
    def teardown_class(cls, **kwargs):
        pass  # the normal teardown procedure will be performed for every test

    def teardown(self):
        """ Delete lot files from instrument.
        """
        super(TestUomLotFileInstallation, self).teardown_class()

    def test_unit_display_options_factory_reset(self):
        """
        V5P2-SYSVRF-15949
        Given a UoM table, containing assays, is on the instrument
        When the instrument is factory reset
        Then the tabled is cleared

        """
        self.logging.info('Test Start: UoM settings factory reset')

        # Carry out a settings install for LCF
        assert self.overwrite_and_program_new_lot_file(DDIMER_HEADER_FILE,
                                                       DDIMER_UNITS_BASE), 'Error programming new tag.'

        self.settings_install_lcf(assay_first_load=False)

        # Verify the LCF is installed
        lot_list = self.wait_for_serial_output(wait_for_value="TYPE:file, STATUS:OK_STATUS",
                                               wrapped_command="file dir lot", test_step=False)
        assert BASE_LOT_NUMBER in lot_list, "Lot file {} has not been found in lot dir".format(BASE_LOT_NUMBER)

        # Read UOM table
        uom_table_after_install = UnitOfMeasureTable.uom_table_list_all()

        # Carry out a factory reset
        self.factory_reset()

        self._wait_for_startup_to_complete()

        # Verify UOM table has been cleared
        uom_table_after_reset = UnitOfMeasureTable.uom_table_list_all()
        self.logging.info("Table after reset:{}:".format(uom_table_after_reset))

        assert uom_table_after_reset != uom_table_after_install

        # Check the UOM table is empty
        uom_table = uom_table_after_reset.replace('UOM LIST', '').strip()
        self.logging.info("Table len: {}".format(len(uom_table)))
        assert len(uom_table) == 0

        self.logging.info('Test End: UoM settings factory reset')
