from __future__ import absolute_import
from parameterized import parameterized

from framework.test.test import BaseTestCase
from framework.util.datacheck import in_tolerance

'''
(test_purpose, cmds_list, expected_rate_change)
PVREL args: channels, direction, dac_magnitude, ramp, dacoffset, waitforcomplete
'''

PVREL_BG_PARAMS_LIST = [
    ("10V/s bg pvrel",
     (
         """
pvrm 1
pv 15 0 60
fllog 16 0 1
pvrel 15 1 1024 10 0 0
delay 1500
fllog 0
"""
     ), 10),

    ("10V/s fg pvrel",
     (
         """
pvrm 1
pv 15 0 60
fllog 16 0 1
pvrel 15 1 1024 10 0 1
fllog 0
"""
     ), 10),

    ("10V/s bg pvrel with stop",
     (
         """
pvrm 1
pv 15 0 60
fllog 16 0 1
pvrel 15 1 1024 10 0 0
delay 1000
pstop 15
fllog 0
"""
     ), 10),

]

'''
(test_purpose, cmds_list)
'''
PVREL_OVERRIDE_PARAMS_LIST = [
    ("PVREL bg when already PVREL bg",
     (
         """
pv 15 0 60
fllog 16 0 1
pvrel 15 1 1024 10 0 0
delay 200
pvrel 1 1 1024 1 0 0
delay 1000
fllog 0
"""
     )),

    ("PVREL fg when already PVREL bg",
     (
         """
pv 15 0 60
fllog 16 0 1
pvrel 15 1 1024 10 0 0
delay 200
pvrel 1 1 1024 1 0 1
fllog 0
"""
     )),

    ("FMOV when already PVREL bg",
     (
         """
pv 15 0 60
fllog 16 0 1
pvrel 15 1 1024 10 0 0
delay 200
fmov 15 0
delay 100
fllog 0

"""
     )),

]

RATE_TOLERANCE = 0.2


class TestApiPvrelBg(BaseTestCase):
    """
    TODOS:
    * Confirm that an error is given if piezo is busy when trying to PV or PVREL after a background PVREL
    * Also check for other fluidic/PV commands that move piezos during background PV (including
      with FSP_SET multi-piezo mapped to single fluidic channel)
    * Includes doing another background PVREL when PVREL still happening.
    * DONE Run background and foreground PVRELs with defined ramp rates and confirm they actually give correct rate
    """

    @parameterized.expand(PVREL_BG_PARAMS_LIST)
    def test_pvrel_ramp_rate(self, test_purpose, cmds, expected_ramp_rate):
        self.logging.info(test_purpose + " started")

        cmd_list = cmds.strip().split('\n')

        output = self.execute_script_using_buff_upload(cmd_list=cmd_list,
                                                       script_run_timeout=60,
                                                       clear_timestamps=False)

        rate = self.extract_ramp_rate_from_timestamped_log(output)

        assert in_tolerance(expected_ramp_rate, rate, RATE_TOLERANCE), \
            "Expected rate {}, actual rate {}".format(expected_ramp_rate, rate)

        self.logging.info(test_purpose + " completed")

    @parameterized.expand(PVREL_OVERRIDE_PARAMS_LIST)
    def test_pvrel_bg_override(self, test_purpose, cmds):
        self.logging.info(test_purpose + " started")

        cmd_list = cmds.strip().split('\n')

        output = self.execute_script_using_buff_upload(cmd_list=cmd_list,
                                                       script_run_timeout=160,
                                                       )

        self.logging.info(test_purpose + " completed")
