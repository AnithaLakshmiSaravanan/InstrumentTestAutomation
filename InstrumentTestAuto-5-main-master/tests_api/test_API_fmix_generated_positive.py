from tests_api.base_API_fmix import BaseApiFmix, DEFAULT_TEST_TIMEOUT_SEC
from parameterized import parameterized


def generate_all_tests():
    """
        returns a list of tuples.
        Each Tuple represents the parameters for a single test run
        this repeats the test for all 4-bit values (1-15) that the channels argument can be set to
     (  test_purpose,
        test_condition,   cmd_args,   expected_string,   max_timeout )
    """
    generated_positive_test_params = []

    '''
       Generate all 4 bit masks
    '''

    def generate_next_4_bit_mask():
        for next_mask in range(1, 16):
            yield next_mask

    # Positive FMIX cmd tests
    # Generate tests for all possible channel combinations
    for channels in generate_next_4_bit_mask():
        generated_positive_test_params.append((
            "happy path valid fluid mix with mandatory args for channel mask value " + str(channels),
            "",
            (channels, "1"),
            "NAME:XMSG_COMMAND_COMPLETE",
            DEFAULT_TEST_TIMEOUT_SEC
        ))

    return generated_positive_test_params


class TestFmixGeneratedPositive(BaseApiFmix):

    @parameterized.expand(generate_all_tests())
    def test_cmd_fmix(self, *args):
        self.check_cmd_fmix(*args)
