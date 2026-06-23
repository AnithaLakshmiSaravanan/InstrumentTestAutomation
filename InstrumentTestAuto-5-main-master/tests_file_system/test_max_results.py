from __future__ import absolute_import
from framework.assay_general.constants import SCRIPT_COMPLETE, TEST_SAVE_AND_UPLOAD
from framework.immuno.base_test_covid_antigen_pooled import BaseTestCovidAntiPooled
from framework.immuno.base_test_immuno import ERROR_IMMUNO_PROCESSING
from framework.test.base_constants import TEST_START, TEST_COMPLETE, OK_STATUS


MAX_RESULTS = 1000
# We need a pooled dry covid test here
LOT_FILE = "dry_lcfs/V11-DRY-SARS-CoV-2-Ag-Ultra-Positive_File1.bin"


class TestMaxResults(BaseTestCovidAntiPooled):

    def add_fake_results(self, count):
        """
        Use TR ADD to create <count> results on instrument
        @param count: int: number of results to create
        @return: str: log
        """
        self.logging.info("Generating {} fake test results".format(count))
        return self.wait_for_serial_output(
            OK_STATUS,
            wrapped_command="tr add {}".format(count),
            timeout=10 + (count / 5),
            test_step=True
        )

    def check_no_of_results(self):
        """
        Check that we have the maximum number of results allowed, contiguously
        @return: int: last test sequence number of current results
        """
        self.logging.info("Confirm we have {} test results".format(MAX_RESULTS))
        results = self.get_results_tsn()
        assert len(results) == MAX_RESULTS, "Expected {} results files to be present".format(MAX_RESULTS)
        assert results[-1] - results[0] == (MAX_RESULTS - 1), \
            "Expected last TSN to be {} more than first".format(MAX_RESULTS - 1)
        return results[-1]

    def execute_dry_pooled_lcf(self, error_condition, script_timeout=90, num_of_patients_to_add=5):
        """
        Run dry pooled covid test with (default 5) made-up patients. Assumes lot file already loaded.
        @param error_condition: str: Error condition to check for
        @param script_timeout: int: how long to let test run for
        @param num_of_patients_to_add: int: how many patients for pooled test (1-5)
        @return: str: log
        """
        self.covid_pooled_antigen_setup_with_patient_user_setup(
            log_in=False,
            scan_lot_file=False,
            num_of_patients_to_add=num_of_patients_to_add,
            enable_pooled_test=False
        )
        self._wait_for_add_sample_indication()
        self._add_sample()
        self._close_the_door()
        script_output = self.wait_for_serial_output(SCRIPT_COMPLETE,
                                                    timeout=script_timeout,
                                                    error_condition=error_condition,
                                                    test_step=False,
                                                    clear_timestamps=False
                                                    )
        if not script_output:
            self.logging.info("Error condition found during pooled dry run")
            return script_output
        test_complete = self.wait_for_serial_output(TEST_SAVE_AND_UPLOAD,
                                                    timeout=60,
                                                    test_step=False,
                                                    error_condition=error_condition)
        self.complete_to_end()
        return test_complete

    def test_max_results(self):
        title = "Max results are limited to {}".format(MAX_RESULTS)
        self.logging.info(TEST_START + title)

        results = self.get_results_tsn()
        assert len(results) == 0, "Expected no results files to be present on starting test"

        self.do_login_admin()
        self._enable_pooled_test_in_settings()

        self.add_fake_results(MAX_RESULTS)
        # Adding fake results takes ages, so wake the screen up before continuing
        self.wake_screen()

        tsn_before_pt = self.check_no_of_results()
        scan_lot_file = True

        for iteration in range(2):
            self.logging.info("Run single patient test: iteration {}".format(iteration))
            assert self.execute_dry_lcf(
                log_in=False,
                scan_lot_file=scan_lot_file,
                lot_file=LOT_FILE,
                error_condition=ERROR_IMMUNO_PROCESSING,
                assay="covidanti",
                sample_type="nasal",
                script_timeout=150
            ), "Result not generated"

            scan_lot_file = False

            tsn_after_pt = self.check_no_of_results()
            assert tsn_after_pt == tsn_before_pt + 1, "Expected 1 more TSN after previous results"

            # Do a pooled test for 5 people and check for 5 more results
            self.logging.info("Run pooled test for 5 results {}".format(iteration))
            self.execute_dry_pooled_lcf(error_condition=ERROR_IMMUNO_PROCESSING)

            tsn_after_pooled = self.check_no_of_results()
            assert tsn_after_pooled == tsn_after_pt + 5, "Expected 5 more TSN after previous results"

            tsn_before_pt = tsn_after_pooled

        self.logging.info(TEST_COMPLETE + title)
