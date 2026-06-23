"""
Test for Covid Antigen assay - Using a Nasal sample type for the products WHO & EUA.
S-RD-DOUT-00229: SARS-CoV-2 Antigen Assay Processing Specification
"""
from framework.assay_general.constants import NO_ERROR_CODE
from framework.immuno.base_test_covid_antigen import BaseTestCovidAnti
from framework.immuno.immuno_constants import NASAL_SWAB

COVID_ANTI_EUA = 'covid_binaries/covid_anti/Master_Covid_Anti_1000243_EUA.lct'
COVID_ANTI_WHO = 'covid_binaries/covid_anti/Master_Covid_Anti_1000243_WHO.lct'


class TestCovidAntiNasalWhoEua(BaseTestCovidAnti):

    def __init__(self):
        super(TestCovidAntiNasalWhoEua, self).__init__()
        self.logging.debug("TestCovidAntiNasalWhoEua.__init__()")

    def setup(self):
        '''Always run at the start of each test'''
        self.setup_class()
        super(TestCovidAntiNasalWhoEua, self).setup()

    def teardown(self):
        ''' Delete lot files from instrument. '''
        self.teardown_class()

    def verify_Covid_Anti_nasal(self):

        self.covid_antigen_setup_no_patient_details(sample='Nasal')

        verdict = self.run_covid_antigen_sequence()

        self.complete_to_end()

        assert verdict, 'COVID failed to generate result - Check if QOS is negative.'

        result = self._verify_sample_type_and_error_code(error_code_expected=NO_ERROR_CODE,
                                                         sample_type_expected=NASAL_SWAB)

        assert result, 'ERROR: Failed to verify Sample type and Error Code.'

        displayed_assays = self.get_displayed_results_from_tr()

        expected_displayed_result_assays = self.get_list_of_expected_displayed_result_assays()

        self.logging.info('Displayed assays from TR: {}'.format(displayed_assays))

        self.logging.info('Expected Displayed assays: {}'.format(expected_displayed_result_assays))

        assert (displayed_assays == expected_displayed_result_assays), 'ERROR: Wrong assays displayed.'

    def test_Covid_Anti_nasal_WHO(self):
        """
                Simulated system test for the Covid Antigen assay using a nasal swab using a WHO-compliant lot file.

                This test follows the complete sequence of steps required to process a nasal sample and display a result.
                It assumes an instrumented device and test strip are available,
                along with a user interface driven via the console.

                Steps:
                    1. The unit under test is prepared to run Covid Antigen assay for WHO.
                    2. A nasal sample is applied.
                    3. The device door is closed.
                    4. Fluid detection triggers are simulated.
                    5. A suitable illumination profile is applied.
                    6. The Covid Antigen WHO result is displayed on the screen.

                   """
        assert self.overwrite_and_program_new_lot_file(lct_file_path=
                                                       COVID_ANTI_WHO), 'Error programming new tag.'

        self.logging.info('*** Test Start: Covid antigen simulated system test - Nasal with WHO lot file.')

        self.verify_Covid_Anti_nasal()

        self.logging.info(
            '*** Test Complete: Covid antigen simulated system test - Nasal with WHO lot file.')

    def test_Covid_Anti_nasal_EUA(self):
        """
                      Simulated system test for the Covid Antigen assay using a nasal swab using a EUA -compliant lot file.

                      This test follows the complete sequence of steps required to process a nasal sample and display a result.
                      It assumes an instrumented device and test strip are available,
                      along with a user interface driven via the console.

                      Steps:
                          1. The unit under test is prepared to run Covid Antigen assay for EUA.
                          2. A nasal sample is applied.
                          3. The device door is closed.
                          4. Fluid detection triggers are simulated.
                          5. A suitable illumination profile is applied.
                          6. The Covid Antigen EUA result is displayed on the screen.

                         """

        assert self.overwrite_and_program_new_lot_file(lct_file_path=
                                                       COVID_ANTI_EUA), 'Error programming new tag.'

        self.logging.info(
            '*** Test Start: Covid antigen simulated system test - Nasal with EUA lot file.')

        self.verify_Covid_Anti_nasal()

        self.logging.info(
            '*** Test Complete: Covid antigen simulated system test - Nasal with EUA lot file.')
