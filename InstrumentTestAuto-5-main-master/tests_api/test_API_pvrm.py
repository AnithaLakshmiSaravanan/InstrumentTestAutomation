from __future__ import absolute_import
from parameterized import parameterized

from framework.immuno.base_test_immuno import BaseTestImmuno, ERROR_IMMUNO_PROCESSING
from framework.test.base_constants import OK_STATUS
from framework.util.datacheck import in_tolerance

'''
(test_purpose, cmds_list, expected_rate_change)
'''

PVRM_PARAMS_LIST = [
    ("0.2V/s, PVRM 0",
                (
"""
pvrm 0
pv 15 0 60
fllog 16 0 1
pv 15 10 0.2
fllog 0
"""
                ), 0.2),
    ("2V/s, PVRM 0",
                (
"""
pvrm 0
pv 15 0 60
fllog 16 0 1
pv 15 10 2
fllog 0
"""
                ), 2.196),
    ("0.2V/s, PVRM 1",
                (
"""
pvrm 1
pv 15 0 60
fllog 16 0 1
pv 15 10 0.2
fllog 0
"""
                ), 0.2),
    ("2V/s, PVRM 1",
                (
"""
pvrm 1
pv 15 0 60
fllog 16 0 1
pv 15 10 2
fllog 0
"""
                ), 2),

    ]

'''
(test_purpose, reset_lot_file, expected_reset_rate)
'''

PVRM_RESET_PARAMS_LIST = [("PVRM 1 and then run strip lot, pvrm should reset (rate 2V/s)",
                           "dry_lcfs/reset_2vs_lot.bin", 2.196)]

RATE_TOLERANCE = 0.05


class TestApiPvrm(BaseTestImmuno):

    @parameterized.expand(PVRM_PARAMS_LIST)
    def test_pvrm_ramp_rate(self, test_purpose, cmds, expected_ramp_rate):

        self.logging.info(test_purpose + " started")

        cmd_list = cmds.strip().split('\n')

        output = self.execute_script_using_buff_upload(cmd_list=cmd_list,
                                                       script_run_timeout=900,
                                                       clear_timestamps=False)

        rate = self.extract_ramp_rate_from_timestamped_log(output)

        assert in_tolerance(expected_ramp_rate, rate, RATE_TOLERANCE), "Expected rate {}, actual rate {}".format(expected_ramp_rate, rate)

        self.logging.info(test_purpose + " completed")

    @parameterized.expand(PVRM_RESET_PARAMS_LIST)
    def test_pvrm_resets(self, test_purpose, reset_lot_file, expected_reset_rate):
        self.logging.info(test_purpose + " started")

        self.wait_for_serial_output(
            wait_for_value=OK_STATUS,
            timeout=30,
            wrapped_command="PVRM 1"
        )

        self.logging.info("The following Dry LCF has no PVRM command but should run like PVRM 0 because this setting should be reset automatically")

        output = self.execute_dry_lcf(error_condition=ERROR_IMMUNO_PROCESSING,
                                      lot_file=reset_lot_file,
                                      assay="CRP",
                                      sample_type="PLASMA",
                                      script_timeout=150,
                                      test_processing_log=True)

        self.logging.info("Dry LCF done")

        rate = self.extract_ramp_rate_from_timestamped_log(output)

        assert in_tolerance(expected_reset_rate, rate, RATE_TOLERANCE), "Expected rate {}, actual rate {}".format(expected_reset_rate, rate)

        self.logging.info(test_purpose + " completed")
