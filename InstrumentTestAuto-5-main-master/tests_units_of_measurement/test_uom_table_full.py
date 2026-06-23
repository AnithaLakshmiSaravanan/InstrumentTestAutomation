from __future__ import absolute_import
from framework.assay_general.UOM_Table import UnitOfMeasureTable
from framework.immuno.base_test_ddimer import BaseTestDDimer
from framework.immuno.immuno_constants import DDIMER_HEADER_FILE

DDIMER_UNITS_BASE = 'ddimer_binaries/DDimer_1000243_UOM_mock.bin'


class TestUomLotFileInstallationTableFull(BaseTestDDimer):

    def setup(self):
        """Always run at the start of each test"""
        self.setup_class()
        super(TestUomLotFileInstallationTableFull, self).setup()

    @classmethod
    def teardown_class(cls, **kwargs):
        pass  # the normal teardown procedure will be performed for every test

    def teardown(self):
        """ Delete lot files from instrument.
        """
        super(TestUomLotFileInstallationTableFull, self).teardown_class()

    def test_uom_table_full(self):
        """
        V5P2-SSYSVRF-16023
        Given a UoM table, containing 20 assays, is on the instrument
        When the use attempts to install an LCF with a new assay
        Then an error is reported

        """
        self.logging.info('Test Start: UoM table full')

        assert self.overwrite_and_program_new_lot_file(DDIMER_HEADER_FILE,
                                                       DDIMER_UNITS_BASE), 'Error programming new tag.'

        uom_dict = {'hba1c': {0: '1 5 HbA1c 2 1 2', 1: '5 1 1 1 1 0 3 0 mmol/mol', 2: '5 2 1 1 1.5 -41 3 1 %'},
                    'ntpro-bnp': {0: '1 30 NTpro-BNP 2 1 2', 1: '30 1 1 1 1 0 4 0 pg/mL',
                                  2: '30 2 0 1 2.5 -51 4 1 ng/L'},
                    'fake1': {0: '1 51 FakeAssay1 2 1 2', 1: '51 1 1 1 1 0 3 0 mmol/mol', 2: '51 2 1 1 1.5 -41 3 1 %'},
                    'fake2': {0: '1 52 FakeAssay2 2 1 2', 1: '52 1 1 1 1 0 3 0 mmol/mol', 2: '52 2 1 1 1.5 -41 3 1 %'},
                    'fake3': {0: '1 53 FakeAssay3 2 1 2', 1: '53 1 1 1 1 0 3 0 mmol/mol', 2: '53 2 1 1 1.5 -41 3 1 %'},
                    'fake4': {0: '1 54 FakeAssay4 2 1 2', 1: '54 1 1 1 1 0 3 0 mmol/mol', 2: '54 2 1 1 1.5 -41 3 1 %'},
                    'fake5': {0: '1 55 FakeAssay5 2 1 2', 1: '55 1 1 1 1 0 3 0 mmol/mol', 2: '55 2 1 1 1.5 -41 3 1 %'},
                    'fake6': {0: '1 56 FakeAssay6 2 1 2', 1: '56 1 1 1 1 0 3 0 mmol/mol', 2: '56 2 1 1 1.5 -41 3 1 %'},
                    'fake7': {0: '1 57 FakeAssay7 2 1 2', 1: '57 1 1 1 1 0 3 0 mmol/mol', 2: '57 2 1 1 1.5 -41 3 1 %'},
                    'fake8': {0: '1 58 FakeAssay8 2 1 2', 1: '58 1 1 1 1 0 3 0 mmol/mol', 2: '58 2 1 1 1.5 -41 3 1 %'},
                    'fake9': {0: '1 59 FakeAssay9 2 1 2', 1: '59 1 1 1 1 0 3 0 mmol/mol', 2: '59 2 1 1 1.5 -41 3 1 %'},
                    'fake10': {0: '1 60 FakeAssay10 2 1 2', 1: '60 1 1 1 1 0 3 0 mmol/mol',
                               2: '60 2 1 1 1.5 -41 3 1 %'},
                    'fake11': {0: '1 61 FakeAssay11 2 1 2', 1: '61 1 1 1 1 0 3 0 mmol/mol',
                               2: '61 2 1 1 1.5 -41 3 1 %'},
                    'fake12': {0: '1 62 FakeAssay12 2 1 2', 1: '62 1 1 1 1 0 3 0 mmol/mol',
                               2: '62 2 1 1 1.5 -41 3 1 %'},
                    'fake13': {0: '1 63 FakeAssay13 2 1 2', 1: '63 1 1 1 1 0 3 0 mmol/mol',
                               2: '63 2 1 1 1.5 -41 3 1 %'},
                    'fake14': {0: '1 64 FakeAssay14 2 1 2', 1: '64 1 1 1 1 0 3 0 mmol/mol',
                               2: '64 2 1 1 1.5 -41 3 1 %'},
                    'fake15': {0: '1 65 FakeAssay15 2 1 2', 1: '65 1 1 1 1 0 3 0 mmol/mol',
                               2: '65 2 1 1 1.5 -41 3 1 %'},
                    'fake16': {0: '1 66 FakeAssay16 2 1 2', 1: '66 1 1 1 1 0 3 0 mmol/mol',
                               2: '66 2 1 1 1.5 -41 3 1 %'},
                    'fake17': {0: '1 67 FakeAssay17 2 1 2', 1: '67 1 1 1 1 0 3 0 mmol/mol',
                               2: '67 2 1 1 1.5 -41 3 1 %'},
                    'fake18': {0: '1 68 FakeAssay18 2 1 2', 1: '68 1 1 1 1 0 3 0 mmol/mol', 2: '68 2 1 1 1.5 -41 3 1 %'}
                    }

        # Clear to ensure clean base
        UnitOfMeasureTable.uom_table_clear()

        # Fill the UOM table with 20 assays
        for key in uom_dict:
            assay_info = uom_dict[key]
            UnitOfMeasureTable.uom_table_add_assay(assay_info[0])
            for info_key in assay_info:
                if info_key != 0:
                    UnitOfMeasureTable.uom_table_add_unit(assay_info[info_key])

        UnitOfMeasureTable.uom_table_save()
        uom_table_after_population = UnitOfMeasureTable.uom_table_list_all().replace('>>> ', '')

        # Carry out a settings install for DDimer LCF - fails and an error 6403 is displayed
        self.settings_install_lcf_with_error(expected_error="err=6403", is_test_step=True)

        # Give time for errors to do their events
        self.wait_for_serial_output("EVENT:{SOURCE:GUI,ID:108", test_step=False)

        uom_table_after_load = UnitOfMeasureTable.uom_table_list_all().replace('>>> ', '')

        # Clear UOM table back to clean state
        UnitOfMeasureTable.uom_table_clear()

        # Check UOM table has not been updated
        if not (uom_table_after_load == uom_table_after_population):
            self.logging.info(
                "UOM lengths: AL: {} AP: {}".format(len(uom_table_after_load), len(uom_table_after_population)))
            self.logging.info("UOM AL: {}".format("EVENT" in uom_table_after_load))
            self.logging.info("UOM AP: {}".format("EVENT" in uom_table_after_population))
        assert uom_table_after_load == uom_table_after_population, 'FAIL: UOM table has changed'

        self.logging.info('Test End: UoM table full')
