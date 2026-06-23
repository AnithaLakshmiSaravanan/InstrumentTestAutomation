from __future__ import absolute_import
from framework.assay_general.base_test_general import BaseTestGeneral
from framework.test.base_constants import TEST_START, TEST_COMPLETE
from tests_magnet.base_test_magnet import BaseTestMagnet


class TestMagentMoveCmds(BaseTestMagnet):

    def test_magnet_move_commands(self):
        title = "Check magnet move commands"
        self.logging.info(TEST_START + title)

        self.magnet_engage()
        engaged_position = self.magnet_get_current_position()
        resp = self.magnet_engage()
        assert "Already at AWAY position" in resp, "Expected magnet to already be engaged"

        self.magnet_home()
        assert self.magnet_get_current_position() < engaged_position, \
            "Expected magnet home position to be less than engaged"
        resp = self.magnet_home()
        assert "Already at HOME position" in resp, "Expected magnet to already be home"

        self.logging.info(TEST_COMPLETE + title)
