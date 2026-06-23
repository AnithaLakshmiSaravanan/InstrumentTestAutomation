from __future__ import absolute_import

from framework.assay_general.constants import SCRIPT_RUNNER_ERROR
from framework.test.test import BaseTestCase
import re

PERIODIC_QUEUE_RE = r"LOG: \[.*\] XActive object event queue \d+\% full"


class TestQueueLogging(BaseTestCase):

    def setup(self):
        self.setup_class()
        super(TestQueueLogging, self).setup()

    def enable_periodic_queue_logging(self):
        self.wait_for_serial_output(
            "RSP:{TYPE:DEV, STATUS:OK_STATUS, PAYLOAD:{}}",
            wrapped_command="DEV QUEUELOG 1",
            error_condition=SCRIPT_RUNNER_ERROR,
            test_step=True)

    def induce_queue_overflow(self):
        return self.wait_for_serial_output(
                "XActive object event queue overflow detected",
                wrapped_command="DEV QUEUEOVERFLOW",
                test_step=True)

    def test_queue_logging(self):
        self.logging.info("Starting test: queue logging")
        # Set up percentage logging
        self.enable_periodic_queue_logging()

        response = self.induce_queue_overflow()
        assert re.search(PERIODIC_QUEUE_RE, response), "No periodic queue logging found before overflow"

        self.logging.info("Completed test: queue logging")
