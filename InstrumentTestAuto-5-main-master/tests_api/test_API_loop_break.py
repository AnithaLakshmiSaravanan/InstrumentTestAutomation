from __future__ import absolute_import
import re
from parameterized import parameterized
from framework.test.test import BaseTestCase

'''
(test_purpose, cmds_list, expected_loop_count)
'''

LOOP_BREAK_COUNT_PARAMS_LIST = [
    ("look break at count equal to",
                ("LOOP_BEGIN",
                 "DELAY 100",
                 "CHANNEL_SUBTRACTION 0 0 0 0 0 0 0 0 0 1000",
                 "CHANNEL_SUBTRACTION 0 0 0 0 1 0 0 0 0 1000",
                 "THRESH_BREAK 3 1 GT 5000",
                 "LOOP_BREAK C EQ 3",
                 "LOOP_END"), 3),

    ("look break at count less than or equal to",
                ("LOOP_BEGIN",
                "DELAY 100",
                "CHANNEL_SUBTRACTION 0 0 0 0 0 0 0 0 0 1000",
                "CHANNEL_SUBTRACTION 0 0 0 0 1 0 0 0 0 1000",
                "THRESH_BREAK 3 1 GT 5000",
                "LOOP_BREAK C LE 3",
                "LOOP_END"), None),

    ("look break at count less than", ("LOOP_BEGIN",
               "DELAY 100",
               "CHANNEL_SUBTRACTION 0 0 0 0 0 0 0 0 0 1000",
               "CHANNEL_SUBTRACTION 0 0 0 0 1 0 0 0 0 1000",
               "THRESH_BREAK 3 1 GT 5000",
               "LOOP_BREAK C LT 5",
               "LOOP_END"), None),

    ("look break at count greater than or equal to", ("LOOP_BEGIN",
               "DELAY 100",
               "CHANNEL_SUBTRACTION 0 0 0 0 0 0 0 0 0 1000",
               "CHANNEL_SUBTRACTION 0 0 0 0 1 0 0 0 0 1000",
               "THRESH_BREAK 3 1 GT 5000",
               "LOOP_BREAK C GE 8",
               "LOOP_END"), 8),

    ("look break at count greater than", ("LOOP_BEGIN",
               "DELAY 100",
               "CHANNEL_SUBTRACTION 0 0 0 0 0 0 0 0 0 1000",
               "CHANNEL_SUBTRACTION 0 0 0 0 1 0 0 0 0 1000",
               "THRESH_BREAK 3 1 GT 5000",
               "LOOP_BREAK C GT 4",
               "LOOP_END"), 5),
    ]

LOOP_BREAK_UNCOND_PARAMS_LIST = [

    ("look break unconditionally", ("LOOP_BEGIN",
               "DELAY 100",
               "CHANNEL_SUBTRACTION 0 0 0 0 0 0 0 0 0 1000",
               "CHANNEL_SUBTRACTION 0 0 0 0 1 0 0 0 0 1000",
               "THRESH_BREAK 3 1 GT 5000",
               "LOOP_BREAK U",
               "LOOP_END"), None),
    ]

LOOP_BREAK_TIME_PARAMS_LIST = [
    ("look break at time greater than",
                ("LOOP_BEGIN",
                 "DELAY 100",
                 "CHANNEL_SUBTRACTION 0 0 0 0 0 0 0 0 0 1000",
                 "CHANNEL_SUBTRACTION 0 0 0 0 1 0 0 0 0 1000",
                 "THRESH_BREAK 3 1 GT 5000",
                 "LOOP_BREAK T GT 50",
                 "LOOP_END"), None),

    ("look break at time less than",
                ("LOOP_BEGIN",
                 "DELAY 100",
                 "LOOP_BREAK T LT 5000",
                 "LOOP_END"), None),

    ("look break at time euqal to",
                ("LOOP_BEGIN",
                 "DELAY 100",
                 "LOOP_BREAK T EQ 250",
                 "LOOP_END"), None),
]

LOOP_NUM_REGEX_PATTERN = re.compile(r".*loop (\d+)")

class TestApiLoopBreak(BaseTestCase):


    def setup(self):
        '''Always run at the start of each test'''
        super(TestApiLoopBreak, self).setup()


    @parameterized.expand(LOOP_BREAK_COUNT_PARAMS_LIST)
    def test_loop_break_count(self, test_purpose, cmd_list, expected_loop_count):

        self.logging.info(test_purpose + "started")

        output = self.execute_script_using_buff_upload(cmd_list=cmd_list)

        matches = LOOP_NUM_REGEX_PATTERN.findall(output)

        final_loop_count = None

        if matches != []:
            final_loop_count = int(matches[len(matches) - 1])

        assert final_loop_count == expected_loop_count, "actual loop count is {}, expected is {}".format(
            final_loop_count, expected_loop_count)

        self.logging.info(test_purpose + "completed")


    @parameterized.expand(LOOP_BREAK_UNCOND_PARAMS_LIST)
    def test_loop_break_uncond(self, test_purpose, cmd_list, expected_loop_count):

        self.logging.info(test_purpose + "started")

        output = self.execute_script_using_buff_upload(cmd_list=cmd_list)

        matches = LOOP_NUM_REGEX_PATTERN.findall(output)

        final_loop_count = None

        if matches != []:
            final_loop_count = int(matches[len(matches) - 1])

        assert final_loop_count == expected_loop_count, "actual loop count is {}, expected is {}".format(
            final_loop_count, expected_loop_count)

        self.logging.info(test_purpose + "completed")



    @parameterized.expand(LOOP_BREAK_TIME_PARAMS_LIST)
    def test_loop_break_time(self, test_purpose, cmd_list, expected_loop_count) :

        self.logging.info(test_purpose + "started")

        output = self.execute_script_using_buff_upload(cmd_list=cmd_list, script_run_timeout=400)

        matches = LOOP_NUM_REGEX_PATTERN.findall(output)

        final_loop_count = None

        if matches != [] :
            final_loop_count = int(matches[len(matches) - 1])

        assert final_loop_count == expected_loop_count, "actual loop count is {}, expected is {}".format(
            final_loop_count, expected_loop_count)

        self.logging.info(test_purpose + "completed")
