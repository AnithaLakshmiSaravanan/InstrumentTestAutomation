from __future__ import absolute_import
import re

from framework.assay_general.base_test_general import BaseTestGeneral


class TestTemperatureRecorded(BaseTestGeneral):
    # fan Controller, external CPLD, external ECHEM,
    # external SPARE(should always be open circuit),
    # heater Plate MCU, heater Plate CPLD, battery monitor
    TEMPS_TO_CHECK = ["fanConTmp", "extCPLDTmp", "extECHEMTmp", "extSPARETmp",
                      "hrtPlate1Tmp", "hrtPlate2Tmp", "batteryTmp"]
    startup_log = ""

    @classmethod
    def setup_class(cls):
        cls.startup_log = super(TestTemperatureRecorded, cls).setup_class()

    @classmethod
    def teardown_class(cls):
        super(TestTemperatureRecorded, cls).teardown_class()

    def setup(self):
        pass  # The normal setup procedure will be run for every test

    def teardown(self):
        pass

    def check_audit_log(self, auditlog):
        temps = self.find_str_in_audit_log_list("INFO | StartUp Temperature Log", auditlog)
        assert temps, "Unable to locate temperatures in audit log"
        self.logging.info("Temperatures found in audit log: {}".format(temps))

        for temp in self.TEMPS_TO_CHECK:
            regexp = temp + r": \-?\d+\.\d+"
            match = re.search(regexp, temps)
            assert match, "Could not find temperature for {} using {}".format(temp, regexp)

    def test_temperature_recorded_in_auditlog_at_startup(self):
        """
            Converted from manual test V5P2-SSYSVRF-6702
        """
        self.logging.info("*** Test Start: Temperature recorded in auditlog at startup")

        audit_log = self.read_auditlog_file()
        self.check_audit_log(audit_log)

        self.logging.info("Check of audit log OK: boot 1")

        self.restart_uut()

        audit_log = self.read_auditlog_file()
        self.check_audit_log(audit_log)

        self.logging.info("Check of audit log OK: boot 2")

        self.factory_reset()

        audit_log = self.read_auditlog_file()
        self.check_audit_log(audit_log)

        self.logging.info("Check of audit log OK: factory reset")

        self.logging.info("*** Test Complete: Temperature recorded in auditlog at startup")
