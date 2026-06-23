from __future__ import absolute_import
import re
from parameterized import parameterized
from framework.test.test import BaseTestCase

'''
(test_purpose, cmds_list, expected_loop_count)
'''

LOOP_LIMIT_PARAMS_LIST = [
    ("check for higher loop limit setting",
                (
"""
loop_begin 1100
delay 1
loop_break C GE 1010
loop_end
"""
                ), 1010),

    ]

LOOP_LIMIT_ERROR_PARAMS_LIST = [
    ("check for error on smaller limit",
                (
"""
loop_begin 1
delay 1
loop_break C GE 10
loop_end
"""
                ), 2),

    ]


LOOP_NUM_REGEX_PATTERN = re.compile(r".*loop (\d+)")

class TestApiLoopLimit(BaseTestCase):


    @parameterized.expand(LOOP_LIMIT_ERROR_PARAMS_LIST)
    def test_loop_limit_error(self, test_purpose, cmd_list, expected_loop_count):

        self.logging.info(test_purpose + "started")

        output = self.execute_script_using_buff_upload(cmd_list=cmd_list.strip().split('\n'), error="ERROR_DXRUNNER_MAX_LOOP_COUNT_EXCEEDED")

        matches = LOOP_NUM_REGEX_PATTERN.findall(output)

        final_loop_count = None

        if matches != []:
            final_loop_count = int(matches[len(matches) - 1])

        assert final_loop_count == expected_loop_count, "actual loop count is {}, expected is {}".format(
            final_loop_count, expected_loop_count)

        self.logging.info(test_purpose + "completed")


    @parameterized.expand(LOOP_LIMIT_PARAMS_LIST)
    def test_loop_limit(self, test_purpose, cmd_list, expected_loop_count):

        self.logging.info(test_purpose + "started")

        output = self.execute_script_using_buff_upload(cmd_list=cmd_list.strip().split('\n'), script_run_timeout = 400)

        matches = LOOP_NUM_REGEX_PATTERN.findall(output)

        final_loop_count = None

        if matches != []:
            final_loop_count = int(matches[len(matches) - 1])

        assert final_loop_count == expected_loop_count, "actual loop count is {}, expected is {}".format(
            final_loop_count, expected_loop_count)

        self.logging.info(test_purpose + "completed")

