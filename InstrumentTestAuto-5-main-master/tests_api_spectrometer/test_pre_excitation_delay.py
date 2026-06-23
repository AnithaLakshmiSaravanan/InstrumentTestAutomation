from __future__ import absolute_import
import re

from framework.assay_general.base_test_general import BaseTestGeneral
from framework.test.base_constants import OK_STATUS


class TestPreExcitationDelay(BaseTestGeneral):

    def test_pre_excitation_delay(self):
        self.log_start("Check pre-excitation delay and integration time parameter to SPTM")

        self.disable_led_check()
        self._open_the_door(wait_for_a_response=False)
        self._insert_a_strip("XMSG_STRIP_DETECTED")

        self.wait_for_serial_output(OK_STATUS,
                                    wrapped_command="INS OCCONFIG 0 3500 4100",
                                    test_step=True)
        self.wait_for_serial_output("NAME:XMSG_SPECTRO_SCAN_DATA_COMPLETED, PAYLOAD:{SOURCE:SpectroScan}}",
                                    wrapped_command="INS SPTM 180 100 2 50 515 530 0 50",
                                    test_step=True,
                                    timeout=45)
        log = self.wait_for_serial_output(OK_STATUS,
                                          wrapped_command="INS SPREG",
                                          test_step=True)
        REGEXP_DELAY_TIME = r'delayTimeCycles\s+: 10'
        match = re.search(REGEXP_DELAY_TIME, log)
        assert match, "Did not find expected delay time in SPREG response"

        REGEXP_INTEGRATION_TIME = r'stCycles\s+: 9952'
        match = re.search(REGEXP_INTEGRATION_TIME, log)
        assert match, "Did not find expected integration time in SPREG response"

        self.log_complete()
