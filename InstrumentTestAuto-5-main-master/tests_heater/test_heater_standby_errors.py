"""
Testing the Heater Standby command, error cases for POCBUG-1999 fix

"""

from __future__ import absolute_import
from framework.assay_general.base_test_general import BaseTestGeneral


class TestHeaterStandby(BaseTestGeneral):
    """Tests of the heater standby
    """


    def test_standby_when_heater_off(self):
        """
         Confirm we get an error when trying to standby after HTR 0
         Confirm we get an error when trying to standby after error state
        """
        test_id = "HTR_STANDBY error after HTR 0"
        self.logging.info("TEST STARTED: {}".format(test_id))

        self.logging.info("Turn off heater")
        self.wait_for_serial_output(wait_for_value="RSP:{TYPE:HTR, STATUS:OK_COMMAND_ACCEPTED",
                                    wrapped_command="INS HTR 0")
        self.logging.info("Attempt standby from off state")
        self.wait_for_serial_output(wait_for_value="RSP:{TYPE:HTR_STANDBY, STATUS:OK_STATUS",
                                    test_step=True,
                                    wrapped_command="INS HTR_STANDBY")
        self.wait_for_serial_output(wait_for_value="Heater Off State: Heater Standby not supported",
                                    test_step=True,)
        self.wait_for_serial_output(wait_for_value="WARN: Entered Error State: Heater should be reset",
                                    test_step=True,)
        self.wait_for_serial_output(wait_for_value="HeaterMonitor,ERROR_CODE:ERROR_OBJECT_NOT_READY",
                                    test_step=True,)

        self.logging.info("Attempt standby from error state")
        self.wait_for_serial_output(wait_for_value="RSP:{TYPE:HTR_STANDBY, STATUS:OK_STATUS",
                                    test_step=True,
                                    wrapped_command="INS HTR_STANDBY")
        self.wait_for_serial_output(wait_for_value="Heater Error State: Heater Standby not supported",
                                    test_step=True,)
        self.wait_for_serial_output(wait_for_value="WARN: Entered Error State: Heater should be reset",
                                    test_step=True,)
        self.wait_for_serial_output(wait_for_value="HeaterMonitor,ERROR_CODE:ERROR_OBJECT_NOT_READY",
                                    test_step=True,)

        self.logging.info("TEST COMPLETED: {}".format(test_id))

