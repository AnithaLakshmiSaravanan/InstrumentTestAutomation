import re
from framework.assay_general.base_test_general import BaseTestGeneral
from framework.assay_general.constants import OCCONFIG_COMPLETE

POS_BASE = 1004
POS_CHANNEL_MULT = 210
POS_WIDTH = 100

class TestSptmPosition(BaseTestGeneral):

    def test_sptm_position(self):
        """
        Automating test for V5P2-SSYSREQ-15172 to check we move to centre of specified channel
        """
        self.log_start("Test optical head moves to centre of channel with SPTM")

        for channel in range(4):
            self.logging.info(f"Check position for channel {channel}")

            left = POS_BASE + channel * POS_CHANNEL_MULT
            right = left + POS_WIDTH
            middle = (left + right) // 2
            self.wait_for_serial_output(OCCONFIG_COMPLETE,
                                        wrapped_command=f"INS OCCONFIG {channel} {left} {right}")
            log = self.wait_for_serial_output("XMSG_SPECTRO_SCAN_DATA_COMPLETED",
                                              wrapped_command=f"INS SPTM 1 100 0 50 515 530 {channel}")
            match = re.search(r'beginPosition\s+=\s+(\d+)', log)
            assert match, "Did not find SPTM beginPosition"
            assert int(match.group(1)) == middle, f"Expected SPTM beginPosition to be {middle} but was {match.group(1)}"

        self.log_complete()
