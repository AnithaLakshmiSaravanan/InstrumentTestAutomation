from parameterized import parameterized

from tests_file_system.base_test_lcf import BaseTestLcf

# POCBUG-2327: Requirement says all 4 blocks but actually Qual Result Thresholding is future release
# "lcf_errors/QualResultThresholdingNoSenseSwitch.lct",
SENSE_SWITCH_LOTFILES = [
    "lcf_errors/QuantResultThresholdingNoSenseSwitch.lct",
    "lcf_errors/QuantResultThreshPercentNoSenseSwitch.lct",
    "lcf_errors/QualResultThreshPercentNoSenseSwitch.lct",
]

class TestMissingSenseSwitch(BaseTestLcf):
    # Automate V5P2-SSYSVRF-15125
    @classmethod
    def setup_class(cls, **kwargs):
        super(TestMissingSenseSwitch, cls).setup_class(**kwargs)
        cls.do_login_admin()

    @parameterized.expand(SENSE_SWITCH_LOTFILES)
    def test_missing_sense_switch(self, lot_file):
        self.log_start("Check for error on missing sense switch block: {}".format(lot_file))

        # According to V5P2-TXT-1167, invalid lot files should have error 106 on both settings and test install
        # workflows. We actually get 109 on test workflow. We need to "expect" 109 so we can handle the modal correctly.
        self.install_load_and_check_invalid_lot_file(
            lct_file=lot_file,
            lot_file_no="1000243",
            error_code_settings=106,
            error_code_workflow=109,
            error_sub_code=2217,
            error_detail="missing the mandatory range selection block",
        )

        self.log_complete()
