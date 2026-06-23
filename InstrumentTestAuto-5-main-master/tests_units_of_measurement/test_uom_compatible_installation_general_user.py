from __future__ import absolute_import
from framework.assay_general.constants import GENERAL_USER_PWD
from framework.assay_general.UOM_Table import UnitOfMeasureTable
from framework.immuno.base_test_ddimer import BaseTestDDimer


BASE_LOT_NUMBER = '5000255.LCF'
COMPAT_LOT_NUMBER = '5000634.LCF'


class TestUomLotFileCompatibleInstallationGenUser(BaseTestDDimer):

    def setup(self):
        """Always run at the start of each test"""
        self.setup_class()
        super(TestUomLotFileCompatibleInstallationGenUser, self).setup()

    @classmethod
    def teardown_class(cls, **kwargs):
        pass  # the normal teardown procedure will be performed for every test

    def teardown(self):
        """ Delete lot files from instrument.
        """
        super(TestUomLotFileCompatibleInstallationGenUser, self).teardown_class()

    def test_compatible_installation_general_user(self):
        """
        V5P2-SSYSVRF-15952
        Given a compatible lot file
        When the lot file is being installed
        Then the instrument will save the lot file without updating related local settings

        Compatible = the units of measure related information in the new lot calibration file is NOT significantly
        different to what is currently configured for an assay ID in the local settings

        Note from req-22263:
        If the information within the lot calibration file would lead to a change in result viewable within the
        test result display, than it is considered to be a 'significantly different' information.
        """
        self.logging.info('Test Start: Compatible LCF load, general user')

        # Carry out a settings install for DDimer LCF 1
        assert self.overwrite_and_program_new_lot_file(lct_file_path="uom/File A 5000255 - one unit.lct"), \
            'Error programming new tag.'
        self.do_login(GENERAL_USER_PWD)
        self.settings_install_lcf(assay_first_load=False, user="general", do_login=False)

        # Verify the LCF is installed
        lot_list = self.wait_for_serial_output(wait_for_value="TYPE:file, STATUS:OK_STATUS",
                                               wrapped_command="file dir lot", test_step=False)
        assert BASE_LOT_NUMBER in lot_list, "Lot file {} has not been found in lot dir".format(BASE_LOT_NUMBER)

        # Read UOM table

        uom_table_before = UnitOfMeasureTable.uom_table_list_all()

        # Carry out a settings install for DDimer LCF 2 (LCF 1 with changes to the LCF outside of the UOM table)
        assert self.overwrite_and_program_new_lot_file(lct_file_path="uom/File D 5000634 - Four Units.lct"), \
            'Error programming new tag.'
        self.settings_install_lcf(user="general", do_login=False)

        # Verify LCF 1 and 2 are installed
        lot_list = self.wait_for_serial_output(wait_for_value="TYPE:file, STATUS:OK_STATUS",
                                               wrapped_command="file dir lot", test_step=False)
        assert COMPAT_LOT_NUMBER in lot_list, "Lot file {} has not been found in lot dir".format(COMPAT_LOT_NUMBER)
        assert BASE_LOT_NUMBER in lot_list, "Lot file {} has not been found in lot dir".format(BASE_LOT_NUMBER)

        # Verify UOM table hasn't been updated

        uom_table_after = UnitOfMeasureTable.uom_table_list_all()

        self.logging.info('Before: {} After {}'.format(uom_table_before, uom_table_after))

        if uom_table_before == uom_table_after:
            self.logging.info("[TEST DEBUGGING] UoM Tables are the same!")
        else:
            self.logging.info("[TEST DEBUGGING] UoM Tables are NOT the same!")

            if len(uom_table_before) == len(uom_table_after):
                for i in range(len(uom_table_before)):
                    if uom_table_before[i] == uom_table_after[i]:
                        self.logging.info(
                            "[TEST DEBUGGING] Characters at index {} is the same Table A Chr: {} , Table B Chr: {}:".format(
                                i, uom_table_before[i], uom_table_after[i]))

                    else:
                        self.logging.info(
                            "[TEST DEBUGGING] Character at index {} is different Table A Chr: {} , Table B Chr: {}".format(
                                i, uom_table_before[i], uom_table_after[i]))

            else:
                self.logging.info("[TEST DEBUGGING] Total number of characters in both tables are NOT the same")

        assert uom_table_after == uom_table_before, "UOM table has changed"
        self.logging.info('Test End: Compatible LCF load')
