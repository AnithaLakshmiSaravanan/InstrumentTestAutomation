"""
Test for D-Dimer assay alternate units verification (PLASMA_FILTER).

This test verifies that the D-Dimer sequence runs without scanning the lot file,
and checks that the displayed units in the result match those defined in the LCF.
"""
from __future__ import absolute_import
from framework.assay_general.base_test_general import MINIMAL_PAUSE
from framework.assay_general.constants import PLASMA_FILTER
from framework.immuno.base_test_ddimer import BaseTestDDimer


DDIMER_UNITS_MG_L = 'ddimer_binaries/assay_processing_lcfs/Master_DDimer_1000243_alt_units.lct'


class TestDDIMERAltUnits(BaseTestDDimer):


    def test_DDIMER_units_mg_L(self):
        """
         Validates the use of alternate units (mg/L) from the Lot Configuration File (LCF) in D-Dimer results.

         This test verifies that the instrument correctly displays units specified in the
         LCF within the D-Dimer result summary, specifically for alternate units like mg/L.

         Raises:
             AssertionError: If programming the new lot file fails, if the D-Dimer
                             result is not generated, or if the displayed units do not
                             match those specified in the LCF.
         """

        assert self.overwrite_and_program_new_lot_file(lct_file_path=
                                                       DDIMER_UNITS_MG_L), 'Error programming new tag.'

        self.logging.info('*** Test Start: DDIMER simulated system test - Alternate units: mg/L.')

        self.settings_install_lcf()

        self.sleep(MINIMAL_PAUSE)

        self.logging.info('Powering off UUT')
        self.power_off_uut()
        self.sleep(30)
        self.logging.info('Powering on UUT')
        self.power_on_uut()

        self.sleep(MINIMAL_PAUSE)

        BaseTestDDimer.set_selftest_optical_bias()

        self.ddimer_setup_no_patient_details(ohct_filter=PLASMA_FILTER, scan_lot_file=False)

        verdict = self.run_ddimer_sequence()

        self.complete_to_end()

        assert verdict, 'FAIL: DDIMER failed to generate result - Check if QOS is negative.'

        displayed_units = [
            self.get_units_of_measurement_from_tr(block_number=2),
            self.get_units_of_measurement_from_tr(block_number=3)
        ]

        expected_units = self.get_units_from_lot_file_with_lot_number(assay_number='3', lot_number='1000243',
                                                                      displayed=True)
        assert displayed_units[0]['indicatedUnitsText'] == expected_units[0]['unitsTextString'], (
            f"Displayed units {displayed_units[0]['indicatedUnitsText']} in the test result "
            f"do not match to the units {expected_units[0]['unitsTextString']} specified in LCF."
        )

        assert displayed_units[1]['indicatedUnitsText'] == expected_units[1]['unitsTextString'], (
            f"Displayed units {displayed_units[1]['indicatedUnitsText']} in the test result "
            f"do not match to the units {expected_units[1]['unitsTextString']} specified in LCF."
        )
        self.logging.info('*** Test Complete: DDIMER simulated system test - Alternate units: mg/L.')


