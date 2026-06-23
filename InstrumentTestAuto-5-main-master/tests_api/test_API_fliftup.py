'''
Created on 18 November 2019

@author: RIH

Check API implementation for FLIFTUP command

'''

from __future__ import absolute_import
from parameterized import parameterized
from framework.application import application
from tests_api.base_api_cmd import BaseClassApi



def generate_all_tests():
    '''
        returns a list of tuples.
        Each Tuple represents the parameters for a single test run
    '''
    CHANNEL_MASK_RANGE = list(range(1, 16))

    generated_positive_test_params = []
    all_test_params = []

    # Positive FLIFTUP cmd tests
    # Generate tests for all possible channel combinations (1 or more bits set)
    for channel in CHANNEL_MASK_RANGE:
        generated_positive_test_params.append((
                "TC 687 happy path with mandatory args for channel decimal value " + str(channel),
                "",
                (channel, "", ""),
                "XMSG_COMMAND_COMPLETE"
       ))

    ''' 
     (  test_purpose,  
        test_condition,   cmd_args,   expected_string )
    '''
    # Define positive tests which use static parameters
    static_positive_test_params = [
    (   "TC 687 happy path with mandatory args minimum speed",
        "",   ("15", "0", "200"),   "XMSG_COMMAND_COMPLETE" ),

    (   "TC 687 happy path with mandatory args maximum speed",
        "",   ("15", "60", "200"),   "XMSG_COMMAND_COMPLETE" ),

    (   "TC 687 happy path with mandatory args minimum timeout",
        "",   ("15", "0", "1"),   "XMSG_COMMAND_COMPLETE" ),

    (   "TC 687 happy path with mandatory args maximum timeout",
        "",   ("15", "0", "600"),   "XMSG_COMMAND_COMPLETE" ),

    (   "TC 687 happy path with missing timeout arg",
        "",   ("15", "0", ""),   "XMSG_COMMAND_COMPLETE" ),

    (   "TC 687 happy path missing optional speed and timeout args",
        "",   ("15", "", ""),   "XMSG_COMMAND_COMPLETE" )]

    # Negative FLIFTUP cmd tests
    static_negative_test_params = [
    (   "TC 687 failure to complete",
        "",   ("15", "0.1", "1"),   "XMSG_COMMAND_FAIL" ),

    (   "TC 687 missing precondition",
        "omit_precondition",   ("15", "0", "200"),   "ERROR_FLUID_CHANNEL_INVALID_MOVE" ),

    (   "TC 687 missing precondition",
        "omit_pv_set",   ("15", "0", "200"),   "ERROR_FLUIDIC_CHANNEL_NO_BLADDER_CONTACT" ),

    (   "TC 687 invalid channel value of zero",
        "",   ("0", "0", "200"),   "ERROR_BAD_ARGS" ),

    (   "TC 687 invalid speed exceeds maximum",
        "",   ("15", "61", "200"),   "ERROR_FLUID_SPEED" ),
    # Temporarily removed, pending POC-7720
    # 
    # (   "TC 687 invalid timeout below minimum",
    #     "",   ("15", "0", "0"),   "ERROR_BAD_ARGS" ),
    # 
    # (   "TC 687 invalid timeout exceeds maximum",
    #     "",   ("15", "0", "601"),   "ERROR_BAD_ARGS" ),

    (   "TC 687 invalid missing all args",
        "",   ("", "", ""),   "ERROR_BAD_ARGS" )]

    # Combine dynamic and static parameter sets
    all_test_params.extend(generated_positive_test_params)
    all_test_params.extend(static_positive_test_params)
    all_test_params.extend(static_negative_test_params)
    
    return all_test_params


class TestApiFLiftup(BaseClassApi):
    
    @parameterized.expand(generate_all_tests())
    def test_cmd_fliftup(self, _test_purpose, test_condition, cmd_args, expected_string):
        # Perform the precondition

        if test_condition != "omit_precondition":
            self.logging.info("OPENING DOOR!")
            self._open_the_door(wait_for_a_response=False)

            if test_condition != "omit_pv_set":
                self.wait_for_serial_output(
                    'OK_COMMAND_ACCEPTED',
                    wrapped_command=application.piezo_voltage(15, 0, 60),
                    test_step=False,
                )

            self.sleep(1)

        # Execute command under test
        output = self.wait_for_serial_output(
            expected_string,
            wrapped_command=application.bladder_liftup(*cmd_args),
            test_step=False,
            error_condition="",
            timeout=25
        )

        self.logging.info(output)
        assert expected_string in output
