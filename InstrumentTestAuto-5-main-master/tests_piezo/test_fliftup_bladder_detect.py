from __future__ import absolute_import
from framework.assay_general.base_test_general import BaseTestGeneral
from framework.test.base_constants import XMSG_COMMAND_COMPLETE


class TestFliftupBladderDetect(BaseTestGeneral):

    def test_fliftup_bladder_detect(self):
        self.log_start("Fliftup bladder detect check")

        self._open_the_door(wait_for_a_response=False)
        self._insert_a_strip("XMSG_STRIP_DETECTED")
        self.wait_for_serial_output(XMSG_COMMAND_COMPLETE)

        log = self.wait_for_serial_output("XMSG_EC_B4_BLDR_UP",
                                          test_step=True,
                                          wrapped_command="INS BLDDETECT 1")
        assert "XMSG_EC_A1_BLDR_UP" in log, "Expected bladder A1 to be up"
        assert "XMSG_EC_B2_BLDR_UP" in log, "Expected bladder B2 to be up"
        assert "XMSG_EC_A3_BLDR_UP" in log, "Expected bladder A3 to be up"

        self.wait_for_serial_output(XMSG_COMMAND_COMPLETE,
                                    wrapped_command="INS PV 15 0 60",
                                    test_step=True)
        self._set_bladder_down(0)
        self._set_bladder_down(1)
        self._set_bladder_down(2)
        self._set_bladder_down(3)

        log = self.wait_for_serial_output("XMSG_EC_B4_BLDR_DOWN",
                                          test_step=True,
                                          wrapped_command="INS BLDDETECT 1")
        assert "XMSG_EC_A1_BLDR_DOWN" in log, "Expected bladder A1 to be down"
        assert "XMSG_EC_B2_BLDR_DOWN" in log, "Expected bladder B2 to be down"
        assert "XMSG_EC_A3_BLDR_DOWN" in log, "Expected bladder A3 to be down"

        self.wait_for_serial_output("OK_COMMAND_ACCEPTED",
                                    wrapped_command="INS FLIFTUP 15",
                                    test_step=True)
        self._clear_bladder_down_all_channels()
        log = self.wait_for_serial_output(XMSG_COMMAND_COMPLETE,
                                          test_step=True,
                                          timeout=30)

        assert "XMSG_EC_A1_BLDR_UP" in log, "Expected bladder A1 to be up"
        assert "XMSG_EC_B2_BLDR_UP" in log, "Expected bladder B2 to be up"
        assert "XMSG_EC_A3_BLDR_UP" in log, "Expected bladder A3 to be up"
        assert "XMSG_EC_B4_BLDR_UP" in log, "Expected bladder B4 to be up"

        self.log_complete()
