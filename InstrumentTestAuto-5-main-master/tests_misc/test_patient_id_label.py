from framework.assay_general.base_test_general import BaseTestGeneral


class TestPatientIdLabel(BaseTestGeneral):

    def test_patient_id_label(self):
        # Automate V5P2-SSYSVRF-16645
        # Testing: Each patient ID label shall have up to 15 characters and end with a null terminator character
        # Although this implies that over 15 is not supported, it doesn't explicitly say so, so we will just check 15

        self.log_start("Test Patient ID label setting max 15 chars")

        self.settings_add_and_load(["patientid1 Thisisatest1234"])
        settings = self.get_settings()
        self.check_settings(settings=settings,
                            expected_settings={'Patient 1 ID Label Name': "Thisisatest1234"},
                            label="Expected patient ID1 to be set")

        self.settings_add_and_load(["patientid2 Thisisatest5678"])
        settings = self.get_settings()
        self.check_settings(settings=settings,
                            expected_settings={'Patient 2 ID Label Name': "Thisisatest5678"},
                            label="Expected patient ID2 to be set")

        self.log_complete()
