from __future__ import absolute_import
from framework.assay_general.base_test_general import BaseTestGeneral
from framework.immuno.immuno_constants import ERROR_BAD_ARGS
from framework.test.base_constants import OK_STATUS


class TestWarbleRange(BaseTestGeneral):

    def oscillate(self, args, wait_for=OK_STATUS, calibrated=True):
        if calibrated:
            cmd = "INS PVCALOSC "
        else:
            cmd = "INS PVOSC "
        return self.wait_for_serial_output(wait_for,
                                           test_step=True,
                                           wrapped_command=cmd + args)

    def test_warble_range(self):
        self.log_start("Warble range checking")

        for calibrated in [True, False]:
            self.logging.info("Check warble range. Calibration used?: {}".format(calibrated))
            self.oscillate("15 1.6 1000 0 0", wait_for='LOG: Oscillating status update: On')
            self.oscillate("15 1.6 1000 0 50")
            self.oscillate("15 1.6 1000 0 100")
            self.oscillate("15 1.6 1000 0 150")
            self.oscillate("15 1.6 1000 0 151", wait_for=ERROR_BAD_ARGS)
            self.oscillate("15 1.6 1000 0 200", wait_for=ERROR_BAD_ARGS)
            self.oscillate("15 0 0", wait_for='LOG: Oscillating status update: Off')

        self.log_complete()
