from __future__ import absolute_import
import re

from framework.assay_general.base_test_general import BaseTestGeneral
from framework.assay_general.constants import SPEC_SCAN_COMPLETE
from framework.test.base_constants import OK_STATUS


class TestPreExcitationDelay(BaseTestGeneral):

    def get_integration_time(self):
        log = self.wait_for_serial_output(OK_STATUS,
                                          wrapped_command="INS SPREG",
                                          test_step=True)
        REGEXP_INTEGRATION_TIME = r'stCycles\s+: (\d+)'
        match = re.search(REGEXP_INTEGRATION_TIME, log)
        assert match, "Did not find expected integration time in SPREG response"
        return int(match.group(1))

    def test_sscparam_integration(self):
        self.log_start("Check SSCPARAM integration time parameter to SSC/SPSC")

        self.disable_led_check()
        self._open_the_door(wait_for_a_response=False)
        self._insert_a_strip("XMSG_STRIP_DETECTED")

        self.wait_for_serial_output(OK_STATUS,
                                    wrapped_command="INS OCCONFIG 0 3500 4100",
                                    test_step=True)
        self.wait_for_serial_output(OK_STATUS,
                                    wrapped_command="INS SSCPARAM 0 25 20 100 3 515 530",
                                    test_step=True)
        self.wait_for_serial_output(SPEC_SCAN_COMPLETE,
                                    wrapped_command="INS SPSC 0 0 10 1",
                                    test_step=True,
                                    timeout=45)

        integration_cycles = self.get_integration_time()
        assert integration_cycles == 4952, "SPSC: Expected 4952 cycles, got {}".format(integration_cycles)

        self.wait_for_serial_output(OK_STATUS,
                                    wrapped_command="INS SSCPARAM 0 5 20 100 3 515 530",
                                    test_step=True)
        self.wait_for_serial_output(SPEC_SCAN_COMPLETE,
                                    wrapped_command="INS SSC 0 10 100 1",
                                    test_step=True,
                                    timeout=45)

        integration_cycles = self.get_integration_time()
        assert integration_cycles == 952, "SSC: Expected 952 cycles, got {}".format(integration_cycles)

        self.log_complete()
