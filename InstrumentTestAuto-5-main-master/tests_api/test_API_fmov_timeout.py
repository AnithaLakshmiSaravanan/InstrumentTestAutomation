from framework.assay_general.base_test_general import BaseTestGeneral
from framework.immuno.immuno_constants import ERROR_BAD_ARGS
from framework.test.base_constants import OK_COMMAND_ACCEPTED
from tests_basic.basic_constants import XMSG_FMOVE_CMPLT, XMSG_COMMAND_COMPLETE


class TestFmovTimeout(BaseTestGeneral):

    def test_fmov_timeout(self):
        self.log_start("Test maximum value of timeout for FMOV and FLIFTUP commands")

        # Check FMOV
        self._open_door_and_insert_strip(scan_lot_file=False, during_test_workflow=False)
        self.wait_for_serial_output(XMSG_FMOVE_CMPLT, wrapped_command="INS FMOV 15 0", test_step=True)
        self.wait_for_serial_output(XMSG_FMOVE_CMPLT, wrapped_command="INS FMOV 15 1 2.5 600", test_step=True)
        self.wait_for_serial_output(XMSG_FMOVE_CMPLT, wrapped_command="INS FMOV 15 0", test_step=True)
        self.wait_for_serial_output(ERROR_BAD_ARGS, wrapped_command="INS FMOV 15 1 2.5 601", test_step=True)
        self.remove_strip_and_close_door()

        # Now check FLIFTUP for same
        self._open_door_and_insert_strip(scan_lot_file=False, during_test_workflow=False)
        self.wait_for_serial_output(XMSG_FMOVE_CMPLT, wrapped_command="INS FMOV 15 0", test_step=True)
        self._set_bladder_down(0)
        self._set_bladder_down(1)
        self._set_bladder_down(2)
        self._set_bladder_down(3)
        self.wait_for_serial_output(XMSG_COMMAND_COMPLETE, wrapped_command="INS PV 15 0 60", test_step=True)
        self.wait_for_serial_output(OK_COMMAND_ACCEPTED, wrapped_command="INS FLIFTUP 15 1.5 600", test_step=True)
        self._clear_bladder_down_all_channels(bladder_up_delay=0.5)
        self.wait_for_serial_output(XMSG_COMMAND_COMPLETE, test_step=True, timeout=30)
        self.wait_for_serial_output(XMSG_FMOVE_CMPLT, wrapped_command="INS FMOV 15 0", test_step=True)
        self.wait_for_serial_output(XMSG_COMMAND_COMPLETE, wrapped_command="INS PV 15 0 60", test_step=True)
        self.wait_for_serial_output(ERROR_BAD_ARGS, wrapped_command="INS FLIFTUP 15 1.5 601", test_step=True)

        self.log_complete()
