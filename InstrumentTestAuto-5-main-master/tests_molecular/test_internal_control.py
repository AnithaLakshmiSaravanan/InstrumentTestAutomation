from __future__ import absolute_import

from parameterized import parameterized

from framework.assay_general.constants import TEST_RUN_READY, MINIMAL_PAUSE
from framework.config.ui_strings import UI_STRINGS
from framework.immuno.base_test_immuno import BaseTestImmuno, ERROR_IMMUNO_PROCESSING
from framework.immuno.immuno_constants import QC_LEVEL_2_LOT_NUMBER_COVID_AG_FLU

'''
(test_name, lot file, expected results) 
'''
INTERNAL_CONTROL_PARAMS_LIST = [
    ("IC overrides OBC",
     "molecular/ic_obc_override.bin",
     {0: "POSITIVE + 3", 1: "POSITIVE + 2", 2: "NEGATIVE - 1"}),
    ("OBC good, IC in zone(s)",
     "molecular/ic_obc_no_override.bin",
     {0: "POSITIVE + 2", 1: "NEGATIVE - 1", 2: "POSITIVE + 3"}),
    ("OBC good, IC NOT in zone(s)",
     "molecular/ic_obc_would_override.bin",
     {0: "NEGATIVE - 1", 1: "POSITIVE + 3", 2: "POSITIVE + 2"}),
]

INTERNAL_CONTROL_ZONE_EDGE_PARAMS_LIST = [
    ("Zone 3 starts at 49999, reading at 49999.9",
     "molecular/ic_obc_override_49999.bin",
     {0: "POSITIVE + 3", 1: "POSITIVE + 2", 2: "NEGATIVE - 1"}),
]


INTERNAL_CONTROL_ERROR_PARAMS_LIST = [
    ("Patient test internal control error", "molecular/ic_obc_error.bin", None),
    ("QC test internal control error", "molecular/ic_obc_error.bin", QC_LEVEL_2_LOT_NUMBER_COVID_AG_FLU),
    ("Zone 3 starts at 50000, reading at 49999.9", "molecular/ic_obc_override_50000.bin", None),
]

# POCBUG-1987 unlikely to be fixed, will be fixed at LCFG level.
# Below scenarios not currently included in this test.
INTERNAL_CONTROL_POCBUG_1987_SCENARIOS_LIST = [
    ("No control threshold POC-18389-R2",
     "molecular/error_no_control_thresh.bin",
     None),
    ("No qualitative threshold POC-18389-R1",
     "molecular/error_no_qual_thresh.bin",
     None),

]

INTERNAL_CONTROL_LCF_ERROR_PARAMS_LIST = [
    ("2 IC blocks error for V5P2-SSYSREQ-22479",
     "molecular/two_ic_blocks_error.bin",
     "ERROR: LF PARSING:: parsing halted at lot ID INTERNAL_CONTROL"),
    ("Internal Control set to use OBC POC-18389-R3",
     "molecular/error_control_as_IC.bin",
     "ERROR: LF PARSING:: parsing halted at lot ID INTERNAL_CONTROL"),
]


class TestInternalControl(BaseTestImmuno):

    @classmethod
    def setup_class(cls):
        pass  # Performed as part of "test setup"

    @classmethod
    def teardown_class(cls):
        pass  # Performed as part of "test teardown"

    def setup(self):
        '''Always run at the start of each test'''
        super(TestInternalControl, self).setup_class(nfc_tag="")
        super(TestInternalControl, self).setup()

    def teardown(self):
        '''Always run at the end of each test'''
        super(TestInternalControl, self).teardown_class()

    @parameterized.expand(INTERNAL_CONTROL_PARAMS_LIST + INTERNAL_CONTROL_ZONE_EDGE_PARAMS_LIST)
    def test_internal_control(self, name, lot_file, expected_results):

        self.logging.info("TEST {} STARTED".format(name))

        assert self.execute_dry_lcf(error_condition=ERROR_IMMUNO_PROCESSING,
                                    lot_file=lot_file,
                                    assay="fluvid-custom",
                                    sample_type="nasal",
                                    script_timeout=120), "Result not generated"

        for index, expected_result in expected_results.items():
            result = self.get_final_qual_text_from_tr(block_number=index)
            assert result == expected_result, \
                "Incorrect result #{} . Expected {}, got {}".format(index, expected_result, result)

        self.logging.info("TEST {} COMPLETED".format(name))

    @parameterized.expand(INTERNAL_CONTROL_ERROR_PARAMS_LIST)
    def test_internal_control_error(self, name, lot_file, qc_lot_number):

        self.logging.info("TEST {} STARTED".format(name))

        run_results = self.execute_dry_lcf(error_condition="ERROR_TEST_INTERNAL_CONTROL_FAIL",
                                           lot_file=lot_file,
                                           assay="fluvid-custom",
                                           sample_type="nasal",
                                           script_timeout=120,
                                           qc_lot_number=qc_lot_number)
        assert run_results is False, "Expected Internal Control error but not seen"

        self.logging.info("TEST {} COMPLETED".format(name))

    @parameterized.expand(INTERNAL_CONTROL_PARAMS_LIST)
    def test_internal_control_qc(self, name, lot_file, expected_results):

        self.logging.info("TEST QC {} STARTED".format(name))

        assert self.execute_dry_lcf(error_condition=ERROR_IMMUNO_PROCESSING,
                                    lot_file=lot_file,
                                    assay="fluvid-custom",
                                    sample_type="nasal",
                                    script_timeout=120,
                                    qc_lot_number=QC_LEVEL_2_LOT_NUMBER_COVID_AG_FLU
                                    ), "Result not generated"

        for index, expected_result in expected_results.items():
            result = self.get_final_qual_text_from_tr(block_number=index)
            assert result == expected_result, \
                "Incorrect result #{} . Expected {}, got {}".format(index, expected_result, result)

        self.logging.info("TEST QC {} COMPLETED".format(name))

    @parameterized.expand(INTERNAL_CONTROL_LCF_ERROR_PARAMS_LIST)
    def test_internal_control_lcf_error(self, name, lot_file, error_condition):

        self.logging.info("TEST {} STARTED".format(name))

        assert self.overwrite_and_program_new_lot_file(file1=lot_file,
                                                       file0="uom_error_case_binaries/file0.bin"), \
            'Error programming new tag.'

        self.do_login_user()
        self._select_patient_test_from_home_screen()
        self._add_patient_details("patient_id", "first_name", "last_name")
        self._wait_for_insert_strip_screen()
        self._open_the_door()
        self._insert_a_strip(UI_STRINGS.ADD_LOT_MODAL)
        self.sleep(MINIMAL_PAUSE)
        self.touch_ui_object(self.po.popups.manual_install_button)
        self.wait_for_serial_output("SCH_STATE_LOT_FETCH_NFC_SCAN", test_step=True)
        serOut = self.wait_for_serial_output(TEST_RUN_READY,
                                             error_condition=error_condition)
        assert serOut is False, "Expected LCF parsing error but not seen"

        self.logging.info("TEST {} COMPLETED".format(name))
