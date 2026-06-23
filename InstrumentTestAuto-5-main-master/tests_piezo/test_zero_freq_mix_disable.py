from __future__ import absolute_import
from framework.assay_general.base_test_general import BaseTestGeneral
from framework.test.base_constants import OK_STATUS



class TestZeroFreqMixDisable(BaseTestGeneral):

    def test_zero_freq_mix_disable(self):
        self.log_start("Setting mix frequency to zero disables mixing")

        self._open_the_door()
        self._insert_a_strip("XMSG_STRIP_DETECTED")

        log = self.wait_for_serial_output(OK_STATUS,
                                          test_step=True,
                                          wrapped_command="INS PVCALOSC 15 1.6 900 10")
        # Check they are oscillating
        for i in range(4):
            assert "LOG: PVCALOSC Chan index {}, Voltage 1.600000, Frequency 900".format(i) in log, \
                "Frequency not set for channel {}".format(i)

        # Now check oscillation goes off
        log = self.wait_for_serial_output("LOG: Oscillating status update: Off",
                                          test_step=True,
                                          wrapped_command='INS PVCALOSC 15 0 0')

        self.log_complete()
