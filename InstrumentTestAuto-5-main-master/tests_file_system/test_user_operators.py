"""
Created on 09 August 2019

Related to FitLinxx added users requiring access/POST API to
https://qa2-tools.quantum.lumiradx.com, which we don't have at the moment.

@author: PS
"""

from __future__ import absolute_import
from framework.application.application import operator_reset
from framework.helpers.helpers import FreyaOutputError
from framework.test.base_constants import OK_STATUS
from framework.test.test import BaseTestCase
from tests_file_system.operator import Operator
from tests_file_system.operator_constants import (ADMIN, MANUFACTURING, MAX_OPERATORS_REACHED_ERROR, OK,
                                                  OPR_NOT_ALLOWED_ERROR, USER, MAX_OPERATORS, DEFAULT_OPERATORS,
                                                  OPR_FS_FAILURE)
from tests_file_system.operator_utils import delete_operators, check_default_operators, list_operators



class TestUserOperators(BaseTestCase):

    @classmethod
    def setup_class(cls, **kwargs):
        # When the spectro cal init is done, it waits for ", }}" after printing spectro cal values. However, the same
        # string appears after the OPR LIST command, which done in setup, below. If the spectro cal init sees the OPR
        # LIST response, it checks the output at that point and fails because the spectro cal values are not present.
        # Quick way to resolve this is to not do the spectro cal init as this test doesn't use it.
        super(TestUserOperators, cls).setup_class(disable_spectro_cal_init=True)
        cls.logging.debug("TestUserOperators.setup_class()")

    @classmethod
    def teardown_class(cls, **kwargs):
        """
        Reset the operator list before exiting
        Base class teardown does the DUT shut down which is mandatory after opr reset
        """
        cls.wait_for_serial_output(
                OK,
                timeout=5,
                wrapped_command=operator_reset)
        super(TestUserOperators, cls).teardown_class()

    def setup(self):
        super(TestUserOperators, self).setup()
        self.logging.info("*** Setup check operators")
        try:
            check_default_operators()
        except AssertionError:
            self.factory_reset()
        self.logging.info("*** Setup complete")

    def teardown(self):
        # Make sure we return to built-in operator mode
        self.logging.info("*** Teardown list operator files")
        self.wait_for_serial_output(OK_STATUS, wrapped_command="FILE DIR op")
        self.logging.info("*** Teardown list operators")
        operators = list_operators()
        if len(operators) != 3:
            self.logging.info("*** Teardown not 3 operators")
            if len(operators) < 10:
                try:
                    self.logging.info("*** Teardown <10 operators, try deleting")
                    delete_operators(self, operators)
                except FreyaOutputError:
                    self.logging.info("*** Teardown delete operators failed, do factory reset")
                    self.factory_reset()
            else:
                self.logging.info("*** Teardown more than 10 operators, do factory reset")
                self.factory_reset()
        else:
            check_default_operators()
        self.logging.info("*** Teardown complete")


    def test_add_built_in_username(self):
        self.logging.info(
            '*** Test Start: Test to verify that attempt to add an operator with built-in usernames ' 
            'will see ERROR_OPERATOR_NOT_ALLOWED error')

        for username in DEFAULT_OPERATORS:
            operator = Operator(username)
            operator.add_to_instrument(self, expect_error=OPR_NOT_ALLOWED_ERROR)

        self.logging.info(
            '*** Test Complete: Test to verify that attempt to add an operator with built-in usernames ' 
            'will see ERROR_OPERATOR_NOT_ALLOWED error')

    def test_add_maximum_operators_and_replace_operator(self):
        self.logging.info('*** Test Start: Test to verify that max custom operators can be added')

        replacement_username = "1"
        replacement_operator = Operator(replacement_username, surname='SecondSurname', forename='SecondForename',
                                        salutation='Mr', initials='MX', role=USER)

        operator_list = [Operator(str(i)) for i in range(1, MAX_OPERATORS+1)]
        extra_operator_list = [Operator(str(j)) for j in range(MAX_OPERATORS+1, MAX_OPERATORS+11)]

        self.logging.info('*** Test Step: Add 1000 operators')
        for operator in operator_list:
            operator.add_to_instrument(self)

        self.logging.info("*** Test Step: Check we have users 1-1000 and mfg user, and don't have admin or general user")
        opr_list = list_operators()
        # TODO assert expected_max_users in out_value, "We don't have {!s} operators listed".format(MAX_OPERATORS+1)
        assert MANUFACTURING in opr_list, "{} operator must not be replaced, but is missing".format(MANUFACTURING)
        assert USER not in opr_list, "{} was not replaced by operator addition".format(USER)
        assert ADMIN not in opr_list, "{} was not replaced by operator addition".format(ADMIN)
        for opr in range(1, MAX_OPERATORS+1):
            assert str(opr) in opr_list, "*** Assertion Error: user {!s} is missing".format(opr)

        self.logging.info("*** Test Step: Replace one of the operators and check it's updated on the instrument.")
        replacement_operator.add_to_instrument(self)
        replacement_operator.check_on_instrument(self)

        self.logging.info("*** Test Step: Try to add more operators while instrument is full")
        for operator in extra_operator_list:
            operator.add_to_instrument(self, expect_error=MAX_OPERATORS_REACHED_ERROR)

        self.logging.info("*** Test Step: Delete all 1000 operators 1 by 1")
        for operator in operator_list:
            assert operator.delete_from_instrument(self), "*** Assertion Error: Operator was not deleted successfully"

        self.logging.info("*** Test Step: Check we now have built in operators again")
        check_default_operators()

        self.logging.info('*** Test Complete: Test to verify that max custom operators can be added')

    def test_added_user_replaces_existing_same_username(self):
        self.logging.info(
            '*** Test Start: Test to verify that newly added operator with the same username replaces the existing username with the new details')
        USERNAME = 'replaceable_username'
        first_operator = Operator(USERNAME, surname='FirstSurname', forename='FirstForename', salutation='Ms',
                                  initials='FX', role=USER)
        second_operator = Operator(USERNAME, surname='SecondSurname', forename='SecondForename', salutation='Mr',
                                   initials='MX', role=ADMIN)
        first_operator.add_to_instrument(self)
        first_operator.check_on_instrument(self)

        second_operator.add_to_instrument(self)
        second_operator.check_on_instrument(self)

        first_operator.delete_from_instrument(self)

        check_default_operators()

        self.logging.info(
            '*** Test Complete: Verify that newly added operator with the same username replaces the existing username with the new details')

    def test_reset_operators(self):
        """
        Test to verify the default operator set is restored after reset
        """
        self.logging.info('*** Test Start:Test to verify the default operator set is restored after reset')

        operator_list = []
        extra_operator_list = []

        for i in range(1, 99):
            operator_list.append(Operator(i))
        for j in range(100, 105):
            extra_operator_list.append((Operator(j)))

        for operator in operator_list:
            operator.add_to_instrument(self)

        out_value = list_operators()
        for i in range(1, 99):
            assert str(i) in out_value
        assert MANUFACTURING in out_value
        assert ADMIN not in out_value
        assert USER not in out_value

        self.wait_for_serial_output(
            wait_for_value=OK,
            timeout=5,
            wrapped_command=operator_reset)

        # We can not add operators after a call to 'reset' and attempting to add will throw ERROR_OPERATOR_FS_FAILURE
        # Make sure attempting to add operators does not cause any other issues than returning FS_FAILURE error
        for operator in extra_operator_list:
            operator.add_to_instrument(self, expect_error=OPR_FS_FAILURE)

        # Power cycle the UUT for the reset to take effect
        self.restart_uut()
        # Now verify if the default operators are present
        check_default_operators()

        self.logging.info('*** Test Complete: Test to verify the default operator set is restored after reset')

    # TODO create a test for operator with non-recommended literals in name when POCBUG-1771 is fixed.
    #  e.g. self.add_single_operator('*', '*', '*', '*', '*', '*', '*', '*', '*', '*')
