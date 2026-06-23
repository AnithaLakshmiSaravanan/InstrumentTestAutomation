import re

from framework.assay_general.constants import SCRIPT_RUNNER_ERROR
from framework.test.nottest import nottest

from framework.assay_general.base_test_general import BaseTestGeneral
from framework.test.base_constants import XMSG_COMMAND_COMPLETE, OK_STATUS


class BaseTestMagnet(BaseTestGeneral):

    def teardown(self):
        # Recalibrate the magnet at the end of each test
        self.magnet_self_calibrate()

    def force_recalibrate(self):
        """
            INS MAG C will normally recalibrate the magnet, but if the magnet has been induced into some errors, then a
             different process may be needed to reset it
        """
        self.magnet_set_engaged(-1)
        self.magnet_set_home(-1)
        self.magnet_home()
        self.magnet_engage()

    @classmethod
    def magnet_self_calibrate(cls):
        """
        Run the magnet self-calibration on demand
        @return: str: log
        """
        return cls.wait_for_serial_output(XMSG_COMMAND_COMPLETE,
                                          wrapped_command="INS MAG C",
                                          error_condition=SCRIPT_RUNNER_ERROR,
                                          timeout=150
                                          )

    @classmethod
    def magnet_set_stored_position(cls, status, position):
        """
        Set the stored position for magnet
        @param status: str: HOME or ENGAGED
        @param position: int: position to set stored value to
        @return: str: log
        """
        return cls.wait_for_serial_output(OK_STATUS,
                                          wrapped_command="INS MAG{} S {}".format(status, position),
                                          )

    @classmethod
    def magnet_set_home(cls, home_position):
        """
        Set the stored home position for magnet
        @param home_position: position to set stored value to
        @return: str: log
        """
        return cls.magnet_set_stored_position("HOME", home_position)

    @classmethod
    def magnet_set_engaged(cls, engaged_position):
        """
        Set the stored engaged position for magnet
        @param engaged_position: position to set stored value to
        @return: str: log
        """
        return cls.magnet_set_stored_position("ENGAGED", engaged_position)

    def magnet_get_current_position(self):
        """
        Get the current position for magnet
        @return: int: current position
        """
        resp = self.wait_for_serial_output(OK_STATUS,
                                           wrapped_command="INS MAGENGAGED P",
                                           )
        match = re.search(r'PAYLOAD:.P:=\s*(\d+)', resp)
        if match:
            return int(match.group(1))

    @classmethod
    def magnet_get_stored_position(cls, status):
        """
        Get the currently stored position for magnet
        @param status: str: HOME or ENGAGED
        @return: int: stored value
        """
        resp = cls.wait_for_serial_output(OK_STATUS,
                                          wrapped_command="INS MAG{} G".format(status),
                                          )
        match = re.search(r'PAYLOAD:.G:=\s*(\d+)', resp)
        if match:
            return int(match.group(1))

    @classmethod
    def magnet_get_home(cls):
        """
        Get the currently stored position for magnet home
        @return: int: stored value
        """
        return cls.magnet_get_stored_position("HOME")

    @classmethod
    def magnet_get_engaged(cls):
        """
        Get the currently stored position for magnet engaged
        @return: int: stored value
        """
        return cls.magnet_get_stored_position("ENGAGED")

    @nottest
    def magnet_do_self_test(self):
        """
        Run the magnet self-test on demand
        @return: str: log
        """
        return self.wait_for_serial_output(XMSG_COMMAND_COMPLETE,
                                           wrapped_command="INS MAG S",
                                           error_condition=SCRIPT_RUNNER_ERROR,
                                           timeout=150)

    def magnet_move(self, move_to, expect_error=None):
        """
        Move the magnet to the specified position
        @param move_to: int|str: 0 (home) or 1 (engaged)
        @param expect_error: Optional str: Specify error condition to expect
        @return: str: log
        """
        expected_result = XMSG_COMMAND_COMPLETE
        error_condition = SCRIPT_RUNNER_ERROR
        if expect_error:
            error_condition = "do_not_stop_on_error"
            expected_result = expect_error
        return self.wait_for_serial_output(expected_result,
                                           wrapped_command="INS MAG {}".format(move_to),
                                           error_condition=error_condition,
                                           test_step=True,
                                           timeout=150)

    def magnet_engage(self, expect_error=None):
        """
        Move the magnet to the engaged position
        @param expect_error: Optional str: Specify error condition to expect
        @return: str: log
        """
        return self.magnet_move(move_to=1, expect_error=expect_error)

    def magnet_home(self, expect_error=None):
        """
        Move the magnet to the home position
        @param expect_error: Optional str: Specify error condition to expect
        @return: str: log
        """
        return self.magnet_move(move_to=0, expect_error=expect_error)

    def magnet_set_debug_level(self, level=None, home_adc=None, engaged_adc=None, home_stop=None, engaged_stop=None,
                               moving_adc=None, cpld_step_count=None):
        """
        Sets debug messaging for magnet. Either specify <level> as the direct bitfield argument to the API,
        or specify which individual debug messages you want to enable and the bitfield will be calculated.
        @param level: Optional int: level bitmap to set (overrides other options), 0 to clear all
        @param home_adc: Optional bool: set true to show debug for this
        @param engaged_adc: Optional bool: set true to show debug for this
        @param home_stop: Optional bool: set true to show debug for this
        @param engaged_stop: Optional bool: set true to show debug for this
        @param moving_adc: Optional bool: set true to show debug for this
        @param cpld_step_count: Optional bool: set true to show debug for this
        @return: str: log
        """
        if level is None:
            level = 0
            # The following uses bitwise assignment operator (|=) to build up bitfield
            if home_adc:
                level |= 1
            if engaged_adc:
                level |= 2
            if home_stop:
                level |= 4
            if engaged_stop:
                level |= 8
            if moving_adc:
                level |= 16
            if cpld_step_count:
                level |= 32
        return self.wait_for_serial_output(OK_STATUS,
                                           wrapped_command="INS MAGPARAMS D {}".format(level))
