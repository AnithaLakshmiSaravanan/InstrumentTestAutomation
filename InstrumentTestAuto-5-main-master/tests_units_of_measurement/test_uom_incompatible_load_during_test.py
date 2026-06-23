from __future__ import absolute_import
from framework.assay_general.UOM_Table import UnitOfMeasureTable
from framework.immuno.base_test_ddimer import BaseTestDDimer
from framework.immuno.immuno_constants import DDIMER_HEADER_FILE

DDIMER_UNITS_BASE = 'ddimer_binaries/DDimer_1000243_UOM_mock.bin'

DDIMER_INCOMPAT_LOAD = 'ddimer_binaries/DDimer_1000143_uom_v3.bin'
DDIMER_INCOMPAT_LOAD0 = 'ddimer_binaries/DDimer_1000143_uom_v3_file0.bin'

DDIMER_1000843_FILE = 'ddimer_binaries/DDimer_1000843.bin'
DDIMER_1000843_FILE0 = 'ddimer_binaries/DDimer_1000843_file0.bin'

DDIMER_1000843 = '1000843.LCF'
BASE_LOT_NUMBER = '1000243.LCF'
INCOMPAT_LOAD_LOT_NUNBER = '1000143.LCF'

class TestUomLotFileIncompatibleLoadDuringTest(BaseTestDDimer):

    def setup(self):
        '''Always run at the start of each test'''
        self.setup_class()
        super(TestUomLotFileIncompatibleLoadDuringTest, self).setup()

    @classmethod
    def teardown_class(cls):
        pass  # the normal teardown procedure will be performed for every test

    def teardown(self):
        """ Delete lot files from instrument.
        """
        super(TestUomLotFileIncompatibleLoadDuringTest, self).teardown_class()


    def test_incompatible_load_during_test(self):
        '''
                V5P2-SSYSVRF-15950
                Given a lot file that is incompatible has been loaded onto the instrument
                When the test strip is inserted
                Then the instrument terminates the test

                Note from req-22271:
                 A loaded lot calibration file is incompatible with the current local settings for units of measure if the lot file version is older than expected or the units of measure block in the
                 lot calibration file is older AND not compatible with the existing local settings (due to different base unit).
                '''

        self.logging.info('Test Start: Incompatible load during test')

        # Carry out a settings install for DDimer LCF
        assert self.overwrite_and_program_new_lot_file(DDIMER_1000843_FILE0,
                                                       DDIMER_1000843_FILE), 'Error programming new tag.'
        self.settings_install_lcf(assay_first_load=False)

        uom_table_at_test_start = UnitOfMeasureTable.uom_table_list_all()

        assert self.overwrite_and_program_new_lot_file(DDIMER_HEADER_FILE,
                                                       DDIMER_UNITS_BASE), 'Error programming new tag.'
        self.demand_load_lcf_with_warning()

        # load DDimer_1000143_uom_v3_lct
        assert self.overwrite_and_program_new_lot_file(DDIMER_INCOMPAT_LOAD0,
                                                       DDIMER_INCOMPAT_LOAD), 'Error programming new tag.'

        self.demand_load_lcf_with_warning()

        # Verify the LCF is installed
        lot_list = self.wait_for_serial_output(wait_for_value="TYPE:file, STATUS:OK_STATUS",
                                               wrapped_command="file dir lot", test_step=False)
        assert BASE_LOT_NUMBER in lot_list, "Lot file {} has not been found in lot dir".format(BASE_LOT_NUMBER)
        assert INCOMPAT_LOAD_LOT_NUNBER in lot_list, "Lot file {} has not been found in lot dir".format(
            INCOMPAT_LOAD_LOT_NUNBER)
        assert DDIMER_1000843 in lot_list, "Lot file {} has not been found in lot dir".format(DDIMER_1000843)

        uom_table_after_change_raw = UnitOfMeasureTable.uom_table_list_all()
        uom_table_after_change = uom_table_after_change_raw.replace('>>> ', '')
        self.logging.info('uom_table after change: {}'.format(uom_table_after_change))

        assert uom_table_at_test_start != uom_table_after_change, 'UOM table has not changed'

        self.override_strip_barcode('1000843')

        self.do_login_user()

        self._select_patient_test_from_home_screen()

        self._add_patient_details(None, None, None)

        self._wait_for_insert_strip_screen()

        self._open_the_door()

        self._insert_a_strip('Loaded script file')

        self.wait_for_serial_output(wait_for_value="UoM compatibility check: lot 1000843 incompatible", test_step=True)
        self.wait_for_serial_output(wait_for_value="Deleted Lot file 1000843 due to error", test_step=True)
        self.wait_for_serial_output(wait_for_value="err=2240", test_step=True)
        self.wait_for_serial_output(wait_for_value="SCH Test Aborted", test_step=True)

        lot_list = self.wait_for_serial_output(wait_for_value="TYPE:file, STATUS:OK_STATUS",
                                               wrapped_command="file dir lot", test_step=False)
        assert BASE_LOT_NUMBER in lot_list, "Lot file {} has not been found in lot dir".format(BASE_LOT_NUMBER)
        assert INCOMPAT_LOAD_LOT_NUNBER in lot_list, "Lot file {} has not been found in lot dir".format(
            INCOMPAT_LOAD_LOT_NUNBER)
        assert DDIMER_1000843 not in lot_list, "Lot file {} has not been found in lot dir".format(DDIMER_1000843)

        self.logging.info('Test End: Incompatible load during test')

