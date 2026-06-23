from __future__ import absolute_import

import re

from framework.eeprom.base_test_eeprom import BaseTestEeprom
from framework.test.base_constants import TEST_STEP

ESTIMATE_REGEXP = r'Spectro self test WarmUp Estimated time in seconds: (\d+)'

ESTIMATION_TABLE = {
    0.910: 540,
    0.915: 480,
    0.920: 360,
    0.925: 330,
    0.930: 270,
    0.935: 240,
    0.940: 180,
    0.945: 150,
    0.950: 90,
}

BIAS_TARGETS = [0.89, 0.925, 0.915, 0.935]
ATTEMPTS = 2

class TestSpectroSelfTestNegativeRamp(BaseTestEeprom):

    @staticmethod
    def estimate_from_bias(bias):
        for band_upper in sorted(ESTIMATION_TABLE.keys()):
            if bias < band_upper:
                return ESTIMATION_TABLE[band_upper]
        return None

    def test_spectro_self_test_warmup_estimate(self):
        # Automate V5P2-SSYSVRF-15089
        self.log_start("Check for warmup time estimation",
                       required_build_type="Release-CI")
        bias = None
        match = None
        for bias_target in BIAS_TARGETS:
            for attempt in range(ATTEMPTS):
                self.logging.info(TEST_STEP + "Bias target {} attempt {}".format(bias_target, attempt+1))
                self.recalibrate_target_bias(bias_target)
                restart_log = self.restart_uut()
                _, meandiff, bias = self._retrieve_plaque_cal_mean_diff_bias(restart_log)
                self.reference_meandiff = meandiff
                match = re.search(ESTIMATE_REGEXP, restart_log)
                if match:
                    break
            assert match, "Could not find instrument warmup estimate in log"
            ins_estimate = int(match.group(1))
            estimate = self.estimate_from_bias(bias)
            self.logging.info("Bias: {} Instrument estimate: {} Calculated estimate: {}".format(
                bias, ins_estimate, estimate))
            assert ins_estimate == estimate, "Instrument and test estimates do not match"

        self.log_complete()
