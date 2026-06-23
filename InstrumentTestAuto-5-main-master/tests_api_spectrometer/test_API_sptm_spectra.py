from framework.assay_general.base_test_general import BaseTestGeneral


class TestSptmSpectra(BaseTestGeneral):


    def test_sptm_spectra(self):
        self.log_start("Test SPTM spectra argument")
        # Currently fails due to POCBUG-1752
        # V5P2-SSYSREQ-15160 The number of spectra is set outside the defined range: 1 - 1800

        command_set = [
            "INS SPTM 1801 100 3 50 515 530 0 100 100 1",
            "INS SPTM 0 100 3 50 515 530 0 100 100 1",
        ]

        for cmd in command_set:
            self.wait_for_serial_output(
                "ERROR_BAD_ARGS",
                wrapped_command=cmd,
                test_step=True,
            )

        self.log_complete()
