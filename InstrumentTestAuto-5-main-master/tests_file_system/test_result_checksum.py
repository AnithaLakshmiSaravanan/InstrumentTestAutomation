from __future__ import absolute_import
from framework.assay_general.base_test_general import BaseTestGeneral
from framework.assay_general.constants import SCRIPT_COMPLETE, INSERT_STRIP_SCREEN, SCRIPT_RUNNER_ERROR
from framework.test.base_constants import OK_STATUS, ASSERTION_ERROR

LOT_FILE = 'dry_lcf_lct/V11-DRY-SARS-CoV-2-Ag-Ultra-Positive.lct'


class TestResultChecksum(BaseTestGeneral):

    def get_crc_for_result(self, test_id):
        """
        Turn test ID into zero-padded test result filename and get CRC
        @param test_id: int: test sequence number for result
        @return: str: log
        """
        cmd = "FILE CRC RESULTS/TR_{:0>5}.dat".format(test_id)
        return self.wait_for_serial_output(OK_STATUS, test_step=True,
                                           wrapped_command=cmd)

    def test_result_checksum(self):
        self.log_start("Checksum in results is checked")

        # Set up existing result
        self.override_strip_barcode(7777777)
        self.execute_dry_lcf(lot_file=LOT_FILE, assay="CovidAnti", sample_type="Nasal")

        results = self.get_results_tsn()

        log = self.get_crc_for_result(results[0])
        assert "LOG: CRC=" in log, "Did not get CRC reported in log"

        self._select_patient_test_from_home_screen()
        self._add_patient_details()
        self._open_door_and_insert_strip(scan_lot_file=False)
        self._select_sample_type(assay="CovidAnti", sample_type="Nasal")
        self._wait_for_add_sample_indication()
        self._add_sample()
        self._close_the_door()
        self.wait_for_serial_output(SCRIPT_COMPLETE,
                                    timeout=90,
                                    error_condition=SCRIPT_RUNNER_ERROR,
                                    )
        output = self.wait_for_serial_output("GUI,ID:119",
                                             test_step=True,
                                             wrapped_command="TR CORRUPT 0")
        self.touch_ui_object(self.po.errors.ok_button_error119, wait_for=INSERT_STRIP_SCREEN, test_step=True)
        assert "ERROR_TESTRECORD_BAD_CRC" in output, ASSERTION_ERROR + "Bad CRC error not found"

        new_results = self.get_results_tsn()
        assert len(new_results) == len(results), "Unexpectedly had additional result saved after corrupt CRC"

        self.log_complete()
