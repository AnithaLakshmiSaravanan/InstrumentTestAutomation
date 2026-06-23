from __future__ import absolute_import
import re

from framework.assay_general.base_test_general import BaseTestGeneral
from framework.test.base_constants import OK_STATUS


REGEXP_PAYLOAD = r'PAYLOAD:{.*= ([0-9.-]+)}}'
RATIO_RANGE = list(range(1, 6))
NEW_RATIOS = [0.926001, 1.0, 7.12567, 20.35689, -15.42986]


class TestFluoroRatioNvm(BaseTestGeneral):

    def setup(self):
        self.saved_ratios = self.get_fluoro_ratios()

    def teardown(self):
        self.set_fluoro_ratios(self.saved_ratios)

    def get_fluoro_ratio(self, index):
        resp = self.wait_for_serial_output(OK_STATUS,
                                           test_step=True,
                                           wrapped_command="INS SPECTRO_GET_FLUORO_RATIO {}".format(index))
        match = re.search(REGEXP_PAYLOAD, resp)
        return float(match.group(1))

    def get_fluoro_ratios(self):
        return [self.get_fluoro_ratio(i) for i in RATIO_RANGE]

    def set_fluoro_ratio(self, index, value):
        self.wait_for_serial_output(OK_STATUS,
                                    test_step=True,
                                    wrapped_command="INS SPECTRO_SET_FLUORO_RATIO {} {}".format(index, value))

    def set_fluoro_ratios(self, ratios):
        return [self.set_fluoro_ratio(i, r) for i, r in enumerate(ratios, start=1)]

    def test_fluoro_ratio_nvm(self):
        self.log_start("Fluoro ratio stored in Non-volatile memory")

        self.set_fluoro_ratios(NEW_RATIOS)
        assert self.get_fluoro_ratios() == NEW_RATIOS, "Ratios did not read back correctly"

        self.restart_uut()

        assert self.get_fluoro_ratios() == NEW_RATIOS, "Ratios did not read back correctly after restart"

        self.log_complete()
