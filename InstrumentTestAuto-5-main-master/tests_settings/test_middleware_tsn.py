from __future__ import absolute_import
import re
from framework.immuno.base_test_immuno import BaseTestImmuno


class TestMiddlewareTSN(BaseTestImmuno):

    def test_tsn_inc_on_middleware(self):
        test_id = "TSN increments when middleware mode entered"
        # Based on Stacey's suggestion in V5P2-IA-67
        self.logging.info("TEST STARTED: {}".format(test_id))

        expect_initial_settings = {
            'EHR Connected': 'false',
            'Kill switch': 'false',
            'Logout After each test': 'false'
        }
        self.check_settings(self.get_settings(), expect_initial_settings)

        initial_stickies = self.get_stickies()
        initial_TSN = initial_stickies['stickyTestSequenceNumber']
        self.logging.info("Original TSN = {}".format(initial_TSN))
        initial_PSID = initial_stickies['stickyPatientSearchId']
        initial_OSN = initial_stickies['stickyOperatorSequenceNumber']

        enable_middleware = self.settings_add_and_load([
            "DirectCommandsEnable 1",
            "ClientEncryptionEnable 1",
        ])
        mw_tsn_regexp = r"Test sequence number incremented from middleware being enabled: (\d+)"
        match = re.search(mw_tsn_regexp, enable_middleware)
        new_tsn = int(match.group(1))

        self.logging.info("Original TSN = {} After middleware enabled = {}".format(initial_TSN, new_tsn))
        assert new_tsn == initial_TSN + 1, "TSN expected to increase on middleware enable"

        reenable_middleware = self.settings_add_and_load([
            "ClientEncryptionEnable 1",
        ])
        match = re.search(mw_tsn_regexp, reenable_middleware)
        assert not match, "TSN not expected to increase on already enabled middleware"

        updated_stickies = self.get_stickies()
        updated_TSN = int(updated_stickies['stickyTestSequenceNumber'])
        self.logging.info("Original TSN = {} After middleware enable repeated = {}".format(initial_TSN, updated_TSN))
        assert updated_TSN == initial_TSN + 1, "TSN expected to stay as is"

        enable_patient_search = self.settings_add_and_load([
            "PatientSearchEnable 1"
        ])

        updated_stickies = self.get_stickies()
        updated_TSN = int(updated_stickies['stickyTestSequenceNumber'])
        assert updated_TSN == initial_TSN + 1, "TSN expected to stay as is"

        disable_middleware = self.settings_add_and_load([
            "DirectCommandsEnable 0",
            "ClientEncryptionEnable 0",
        ])

        updated_stickies = self.get_stickies()
        updated_TSN = int(updated_stickies['stickyTestSequenceNumber'])
        self.logging.info("Original TSN = {} After middleware disabled = {}".format(initial_TSN, updated_TSN))
        assert updated_TSN == initial_TSN + 1, "TSN expected to stay as is"

        # Repeat enable
        enable_middleware = self.settings_add_and_load([
            "DirectCommandsEnable 1",
            "ClientEncryptionEnable 1",
        ])
        mw_tsn_regexp = r"Test sequence number incremented from middleware being enabled: (\d+)"
        match = re.search(mw_tsn_regexp, enable_middleware)
        new_tsn = int(match.group(1))
        self.logging.info("Original TSN = {} After middleware re-enabled = {}".format(initial_TSN, new_tsn))
        assert new_tsn == initial_TSN + 2, "TSN expected to increase on middleware enable"

        disable_middleware = self.settings_add_and_load([
            "DirectCommandsEnable 0",
            "ClientEncryptionEnable 0",
        ])

        updated_stickies = self.get_stickies()
        updated_TSN = int(updated_stickies['stickyTestSequenceNumber'])
        self.logging.info("Original TSN = {} After middleware disabled again = {}".format(initial_TSN, updated_TSN))
        assert updated_TSN == initial_TSN + 2, "TSN expected to stay as is"

        self.logging.info("TEST COMPLETED: {}".format(test_id))

    def test_tsn_not_inc_on_boot(self):
        test_id = "TSN doesn't increment on boot in middleware mode"
        self.logging.info("TEST STARTED: {}".format(test_id))

        expect_initial_settings = {
            'EHR Connected': 'false',
            'Kill switch': 'false',
            'Logout After each test': 'false'
        }
        self.check_settings(self.get_settings(), expect_initial_settings)

        initial_stickies = self.get_stickies()
        initial_TSN = initial_stickies['stickyTestSequenceNumber']
        initial_PSID = initial_stickies['stickyPatientSearchId']
        initial_OSN = initial_stickies['stickyOperatorSequenceNumber']

        enable_middleware = self.settings_add_and_load([
            "DirectCommandsEnable 1",
            "ClientEncryptionEnable 1",
        ])
        mw_tsn_regexp = r"Test sequence number incremented from middleware being enabled: (\d+)"
        match = re.search(mw_tsn_regexp, enable_middleware)
        new_tsn = int(match.group(1))
        self.logging.info("Original TSN = {} After middleware enabled = {}".format(initial_TSN, new_tsn))

        assert new_tsn == initial_TSN + 1, "TSN expected to increase on middleware enable"

        self.logging.info("Rebooting Instrument")
        self.restart_uut()

        self.sleep(40)

        rebooted_stickies = self.get_stickies()
        rebooted_TSN = rebooted_stickies['stickyTestSequenceNumber']
        self.logging.info("Pre-reboot TSN = {} After reboot = {}".format(new_tsn, rebooted_TSN))

        assert rebooted_TSN == initial_TSN + 1, "TSN expected to stay as is after reboot"

        disable_middleware = self.settings_add_and_load([
            "DirectCommandsEnable 0",
            "ClientEncryptionEnable 0",
        ])

        self.logging.info("TEST COMPLETED: {}".format(test_id))
