from __future__ import absolute_import
import re

import numpy

from framework.assay_general.base_test_general import BaseTestGeneral
from framework.test.base_constants import OK_STATUS

REGEXP_ECHEM_LOG = r'PAYLOAD:{ECHEM CONTACTS:{ CONTACT\[\s*(\d+)\]: \[(.*)\].*ECHEM CONTACT VOLTAGES: \[(.*)\]'


class TestContactStatus(BaseTestGeneral):

    def enable_contact_logging(self):
        return self.wait_for_serial_output(
            wait_for_value=OK_STATUS,
            wrapped_command='INS FLLOG 12 2',
            test_step=False,
            timeout=5
        )

    def test_contact_status(self):
        self.log_start("Contact Status calculation check")

        self._open_the_door()
        self._insert_a_strip("XMSG_STRIP_DETECTED")
        self.enable_contact_logging()
        log = self.wait_for_serial_output("}ECHEM CONTACT VOLTAGES: [")
        self.disable_piezo_logging()
        matches = re.search(REGEXP_ECHEM_LOG, log)
        if matches:
            contact = int(matches.group(1))
            values = str(matches.group(2)).split(', ')
            values = [float(x) for x in values]
            voltages = str(matches.group(3)).split(', ')
            voltages = [float(x) for x in voltages]
        else:
            assert False, "Could not find match with: {}".format(log)

        # Sort the 2 halves of the array
        low_excitation = sorted(values[:16])
        high_excitation = sorted(values[16:])
        lowVolts = numpy.average(low_excitation[:3])
        highVolts = numpy.average(high_excitation[-3:])
        ContactVolts = highVolts - lowVolts
        self.logging.info("Contact low excitation: {}".format(low_excitation))
        self.logging.info("Contact high excitation: {}".format(high_excitation))
        self.logging.info("Contact voltages: {}".format(voltages))
        self.logging.info("Calculated voltage: {}".format(ContactVolts))
        self.logging.info("Contact ID: {}".format(contact))
        assert numpy.isclose(voltages[contact], ContactVolts, atol=0.0001), \
            "Calculated contact voltage did not match logged value"

        self.log_complete()
