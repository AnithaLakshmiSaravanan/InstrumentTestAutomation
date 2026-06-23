"""
Check API implementation for FSP_SET and FSP_CLEAR commands

Jama ID: V5P2-SSYSVRF-15007
"""

from __future__ import absolute_import

import re

from parameterized import parameterized

from framework.application.application import map_piezos_to_fluidic_channel as fsp_set, \
    clear_piezo_mappings as fsp_clear
from framework.assay_general.base_test_general import BaseTestGeneral
from framework.assay_general.constants import FSP_BAD_ARGS
from framework.immuno.immuno_constants import CHANNEL_1, CHANNEL_2, CHANNEL_3, CHANNEL_4

CHANNELS = (CHANNEL_1, CHANNEL_2, CHANNEL_3, CHANNEL_4)


# During anti-tests, the log produces what looks like lots of test failures,
#  add an obvious marker.
FAILURE_EXPECTED_MSG = "--- (failure was expected)"

def generate_mask_to_piezo_matches():
    """ Generator yielding flag-to-piezo matches, returning values:

        (0b0001, ("0",)),
        (0b0010, ("1",)),
        ...
        (0b1110, ("1", "2", "3")),
        (0b1111, ("0", "1", "2", "3")),
    """
    for mask in range(0b0001, 0b10000):
        yield (mask, tuple(BaseTestGeneral._extract_channel_list_from_mask(mask)))


class TestApiCmdFSP(BaseTestGeneral):


    def setup(self):
        self.__reset_fsp_state_via_door_toggle()


    @classmethod
    def teardown_class(cls):
        cls.heater_post_check = False
        super(TestApiCmdFSP, cls).teardown_class(format_sd=False)


    def __check_expected_piezos_in_response(self, response, piezo_list):
        """Take a list of piezos and assert that they appear in the FSP_SET response text"""
        self.logging.info("Checking piezos {} were mapped".format(piezo_list))
        for piezo in piezo_list:
            assert "Piezo{}".format(piezo) in response, (
                "*** FAIL: Piezo{} was not mapped".format(piezo)
            )


    def __clear_fsp(self):
        self.logging.debug('*** Clearing mapped piezos')
        self.wait_for_serial_output(
            wait_for_value="RSP:{TYPE:FSP_CLEAR, STATUS:OK_STATUS",
            wrapped_command=fsp_clear(),
            test_step=True,
            timeout=5
        )
    

    def __set_fsp(self, channel, piezo_mask):
        # Call FSP_SET with a piezoFlags bitmap
        self.logging.debug('*** Setting channel {} with mask {}'.format(channel, piezo_mask) )
        return self.wait_for_serial_output(
            wait_for_value="RSP:{TYPE:FSP_SET, STATUS:OK_STATUS",
            wrapped_command=fsp_set(channel, piezo_mask),
            error_condition=FSP_BAD_ARGS,
            timeout=5
        )


    def __clear_and_set_fsp(self, channel, piezo_mask):
        """Clear any existing piezo mappings and map a new set of piezos (identified by the PiezoFlag) to the channel"""
        self.__clear_fsp()
        return self.__set_fsp(channel, piezo_mask)


    def __reset_fsp_state_via_door_toggle(self):
        """ Open and close the door
        Returns a tuple of (opendoor serial output , closedoor serial output)
        """
        self.logging.debug("*** FSP reset via open/close door")
        open_output = self._open_the_door(wait_for="Fluidic Controllers sent home")
        close_output = self._close_the_door(wait_for="Fluidic Controllers sent home")

        return open_output, close_output


    @parameterized.expand(generate_mask_to_piezo_matches())
    def test_fsp_set_maps_correct_piezos(self, piezo_mask, piezo_list):
        """FSP_SET is documented in section 6.6.18 of GAS document S-RD-DOUT-00224 Instrument Embedded Application APIs.

        This test will use FSP_SET to map each channel to the corresponding list of piezos of a given piezo flag,
        clearing the mapping between each call to FSP_SET, by use of FSP_CLEAR.
        
        To verify the correct piezos have been mapped, we check the log output contains the correct piezo names, e.g. "Piezo2".
        In doing so we confirm that any combination of piezos can be mapped to any channel.
        """
        test_name = "FSP_SET API test to map each channel to piezo bit-mask ( {} --> {} )".format(piezo_mask, piezo_list)
        self.logging.info('*** Test Start: {}'.format(test_name))

        for channel in CHANNELS:
            step_number = "{}.{}".format(channel, piezo_mask)
            self.logging.info("\n*** --- Channel.Mask = {}".format(step_number) )

            response_log = self.__clear_and_set_fsp(channel, piezo_mask)
            assert response_log, "Failed to get a response : step {} response log was {}".format(step_number, response_log)

            self.__check_expected_piezos_in_response(response_log, piezo_list)

        self.logging.info('*** Test Complete: {}'.format(test_name))


    def test_fsp_set_fails_without_fsp_clear(self):
        """Test to check that no attempts to call FSP_SET succeed before an FSP_CLEAR

        A single test to ensure that no combination of mapping piezo mask to a channel
        can succeed.
        """

        # Example output from failed FSP setting
        # Dated 12 NOV 2021 , output may change in future, re-check
        """
        *** Test Start: Confirm FSP_SET before FSP_CLEAR always fails
        Wait_for 5s command called with cmd: INS FSP_SET 1 0 and string: OK_STATUS
        INS FSP_SET 1 0

        FSP_SET : Usage : FSP_SET channel piezoFlags
        RSP:{TYPE:FSP_SET, STATUS:ERROR_BAD_ARGS, PAYLOAD:{}}
        LOG: MEAS_STATE_IDLE

        ct.timed_out waiting for:= "OK_STATUS"
        2021-11-11 17:12:02,143 - framework.test.test - ERROR - *** wait_for_serial_output returning False
        """
        test_name = "Confirm FSP_SET before FSP_CLEAR always fails"
        self.logging.info('*** Test Start: {}'.format(test_name))

        channel_piezo_pairs = [(c, m) for c in CHANNELS for m in range(0b0001, 0b10000)]

        for channel, mask in channel_piezo_pairs:
            params = {
                "channel": channel,
                "piezo_mask": mask,
            }
            fsp_set_result = self.__set_fsp(**params)

            assert fsp_set_result == False, (
                "Unexpectedly set channel {channel} with mask {piezo_mask} where it should have failed.".format(**params)
                )
            self.logging.info(FAILURE_EXPECTED_MSG)

        self.logging.info('*** Test Complete: {}'.format(test_name))


    def test_fsp_set_fails_if_performed_twice(self):
        """Test to check that no attempts to call FSP_SET succeed after an FSP_SET to a same channel
        """
        test_name = "Confirm repeated FSP_SET fails"
        self.logging.info('*** Test Start: {}'.format(test_name))

        channel_piezo_pairs = [(c, m) for c in CHANNELS for m in range(0b0001, 0b10000)]

        for channel, mask in channel_piezo_pairs:
            params = {
                "channel": channel,
                "piezo_mask": mask,
            }

            self.__clear_fsp()

            fsp_set_result = self.__set_fsp(**params)
            assert fsp_set_result is not False, "Failed to set FSP channel {channel} with mask {piezo_mask} when it should have succeeded.".format(**params)

            fsp_set_result = self.__set_fsp(**params)
            assert fsp_set_result is False, (
                "Unexpectedly repeated setting channel {channel} with mask {piezo_mask} where it should have failed.".format(**params)
                )

            self.logging.info(FAILURE_EXPECTED_MSG)

        self.logging.info('*** Test Complete: {}'.format(test_name))


    def test_fsp_set_is_reset_after_door_open(self):
        """Test to check that the FSP state is indeed cleared by a door open/close
        """

        # Dated 12 NOV 2021 , output may change in future, re-check
        """
        Opening Door
        Wait_for 15s called with string: NAME:XMSG_COMMAND_COMPLETE, PAYLOAD:{SOURCE:Fluid Ctrl Master
        >>> EVENT:{SOURCE:INS,ID:99,NAME:XMSG_DOOR_OPENED, PAYLOAD:{SOURCE:CpldPolling}}
        LOG: FSP: Piezo0:
        LOG: FSP: Piezo1:
        LOG: FSP: Piezo2:
        LOG: FSP: Piezo3:
        LOG: Fluidic Controllers sent home
        LOG: MEAS_STATE_IDLE
        LOG: Door Opened ACK
        """
        test_name = "Confirm door open/close resets FSP state"
        self.logging.info('*** Test Start: {}'.format(test_name))

        self.__clear_fsp()
        self.__set_fsp(CHANNEL_1, 0b0011)

        self.logging.info("*** Opening/closing door to reset the FSP state")
        ser_open, ser_close = self.__reset_fsp_state_via_door_toggle()
        
        no_reset_message = "Door open/close did not reset FSP state"

        expected_lines = ["FSP: Piezo{}:".format(n) for n in range(0,4)]

        found_lines = re.findall(r"FSP: Piezo\d:\s*$", ser_open, flags=re.MULTILINE)
        assert found_lines, "{}: found no 'FSP: Piezo' strings in open-door output".format(no_reset_message)
        found_lines = [str(line).strip() for line in found_lines]

        expected_lines.sort(), found_lines.sort()

        assert expected_lines == found_lines, "{}: expected {} , found {}".format(no_reset_message, expected_lines, found_lines)
        assert self.__set_fsp(CHANNEL_1, 0b0011) is False, "FSP_SET was successful after door open/close, should have failed."

        self.logging.info('*** Test Complete: {}'.format(test_name))
