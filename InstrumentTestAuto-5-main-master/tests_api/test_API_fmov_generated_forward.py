from tests_api.base_API_fmov import BaseFMOVApiCmd, MIN_SIMULATED_TARGET_POSITION, \
    MAX_SIMULATED_TARGET_POSITION, DEFAULT_TEST_TIMEOUT_SEC
from parameterized import parameterized


def generate_all_tests():
    """
        returns a list of tuples.
        Each Tuple represents the parameters for a single test run
        this repeats the test for all 4-bit values (1-15) that the channels argument can be set to
     (  test_purpose,  
        test_condition,   cmd_args,   move_type,   expected_resp,
        max_timeout )

     test_condition - specifies starting point (previous fluid position)

    """
    def generate_next_4_bit_mask():
        for next_mask in range(1, 16):  # Note that all channel combinations can be moved
            yield next_mask

    def generate_next_valid_target_position():
        for target_pos in range(MIN_SIMULATED_TARGET_POSITION, MAX_SIMULATED_TARGET_POSITION + 1):
            yield target_pos

    #######################
    # Define positive tests
    #######################
    # Generate positive tests for all possible FORWARD channel and target position combinations
    forward_test_params = []
    for channels in generate_next_4_bit_mask():
        for target_position in generate_next_valid_target_position():
            forward_test_params.append((
                "happy path valid forward fluid move with mandatory args for channel mask value " + str(
                    channels) + ", target position " + str(target_position),
                (str(channels), str(target_position - 1)),
                # Precondition specifies starting point (previous fluid position)
                (str(channels), str(target_position)),
                "FORWARD",
                "NAME:XMSG_COMMAND_COMPLETE",
                DEFAULT_TEST_TIMEOUT_SEC
            ))

    return forward_test_params


class TestFmovGeneratedForward(BaseFMOVApiCmd):

    @parameterized.expand(generate_all_tests())
    def test_cmd_fmov(self, *args):
        self.check_cmd_fmov(*args)
