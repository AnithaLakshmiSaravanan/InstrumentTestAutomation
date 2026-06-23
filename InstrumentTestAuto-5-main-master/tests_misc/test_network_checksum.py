from __future__ import absolute_import
from framework.assay_general.base_test_general import BaseTestGeneral
from framework.test.base_constants import WARN_SYSTEM_POWERING_OFF


class TestNetworkChecksum(BaseTestGeneral):

    def test_network_checksum(self):
        self.log_start("Use checksum in network communication")

        log = self.wait_for_serial_output("WARN: FLX RECOVERY: --IRRECOVERABLE--",
                                          test_step=True,
                                          wrapped_command="network echodata cc 10")
        assert "CheckSum Fail" in log, "Expected failed checksums on network"
        self.wait_for_serial_output(WARN_SYSTEM_POWERING_OFF,
                                    test_step=True)

        # Wait a bit and turn back on to do tear down
        log = self.sleep(10).strip()
        assert log == "", "Expected no logging while instrument is off"
        self.power_on_uut()

        self.log_complete()
