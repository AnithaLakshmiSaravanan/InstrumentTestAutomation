from __future__ import absolute_import
from datetime import datetime

from framework.application.application import operator_add, operator_print
from framework.config.ui_strings import UI_STRINGS
from framework.immuno.immuno_constants import ERROR
from .operator_utils import delete_single_operator
from tests_file_system.operator_constants import (ADMIN, OK, SINGLE_OP_USERNAME, USER, OPR_REMOVE_MSG)

# today
[YEAR, MONTH, DAY] = datetime.now().timetuple()[:3]


class Operator(object):
    """
    Simple class to represent an operator
    Note the validation on setter properties can be removed if we want to test operator with invalid values
    """

    def __init__(self, username=SINGLE_OP_USERNAME, password='password', salutation='Ms', forename='Tester',
                 initials='T', surname='Test', role=ADMIN, exp_day=DAY, exp_month=MONTH, exp_year=YEAR + 1):
        self._username = str(username)
        self._password = str(password)
        self._salutation = str(salutation)
        self._forename = str(forename)
        self._surname = str(surname)
        self._initials = str()
        self._role = str()
        self._pw_expiry_year = 0
        self._pw_expiry_month = 0
        self._pw_expiry_day = 0
        self._isOnInstrument = False

        self.initials = str(initials)
        self.role = str(role)
        self.pw_expiry_year = exp_year
        self.pw_expiry_month = exp_month
        self.pw_expiry_day = exp_day

    @property
    def username(self):
        return self._username

    @property
    def password(self):
        return self._password

    @property
    def salutation(self):
        return self._salutation

    @property
    def forename(self):
        return self._forename

    @property
    def initials(self):
        return self._initials

    @initials.setter
    def initials(self, initials):
        # Only set initial if it's valid, this could be edited to track if we have invalid initials and raise warning
        # if tester tries to add this operator without expecting an error.
        if len(initials) < 3 and type(initials) is str:
            self._initials = str(initials)
        else:
            raise ValueError("Initial must be a 2 character string")

    @property
    def surname(self):
        return self._surname

    @property
    def role(self):
        return self._role

    @role.setter
    def role(self, role):
        # Only set role if it's valid, this could be edited to track if we have invalid role and raise warning
        # if tester tries to add this operator without expecting an error.
        if role in [ADMIN, USER]:
            self._role = str(role)
        else:
            raise ValueError("Role must be admin or user")

    @property
    def pw_expiry_month(self):
        return self._pw_expiry_month

    @pw_expiry_month.setter
    def pw_expiry_month(self, month):
        # Only set expiry month if it's valid, this could be edited to track if we have invalid expiry month and raise warning
        # if tester tries to add this operator without expecting an error.
        if 1 <= month <= 12:
            self._pw_expiry_month = month
        else:
            raise ValueError("Month must be 1-12")

    @property
    def pw_expiry_day(self):
        return self._pw_expiry_day

    @pw_expiry_day.setter
    def pw_expiry_day(self, day):
        # Only set expiry day if it's valid, this could be edited to track if we have invalid expiry day and raise warning
        # if tester tries to add this operator without expecting an error.
        if 1 <= day <= 31:
            if day == 29 and self.pw_expiry_month == 2:
                self._pw_expiry_day = 28
            else:
                self._pw_expiry_day = day
        else:
            raise ValueError("Day must be 1-31")

    @property
    def pw_expiry_year(self):
        return self._pw_expiry_year

    @pw_expiry_year.setter
    def pw_expiry_year(self, year):
        # Only set expiry year if it's valid, this could be edited to track if we have invalid expiry year and raise warning
        # if tester tries to add this operator without expecting an error.
        if len(str(year)) == 4:
            self._pw_expiry_year = year
        else:
            raise ValueError("Year must be a 4 digit number")

    def check_on_instrument(self, calling_class):
        """ Method to verify the instrument has this operator's details stored correctly
        Args:
            calling_class (BaseTestCase): Instance of the class that called this method.  Must inherit BaseTestCase
                (not necessarily directly) e.g. delete_from_instrument(self)
        Raises:
            AssertionError if a value isn't as expected.
        """
        out = calling_class.wait_for_serial_output(
            wait_for_value=OK,
            timeout=5,
            wrapped_command=operator_print(self.username))
        calling_class.logging.info("*** Checking operator {}".format(self.username))
        for attr in dir(self):
            if attr != 'password':
                try:
                    if isinstance(getattr(Operator, attr), property):
                        value = getattr(self, attr)
                        if attr == 'role':
                            if value == ADMIN:
                                assert "Administrator" in out, "*** Assertion Error: Value for {} is {} but was not found on instrument".format(
                                    attr, value)
                            elif value == USER:
                                assert "General" in out, "*** Assertion Error: Value for {} is {} but was not found on instrument".format(
                                    attr, value)
                        else:
                            assert str(
                                value) in out, "*** Assertion Error: Value for {} is {} but was not found on instrument".format(
                                attr, value)
                except AttributeError:
                    pass  # If one of our attrs isn't a proper attribute, just ignore it.

    def add_to_instrument(self, calling_class, expect_error=None):
        """ Method to add this operator to the instrument using OPR ADD command
        Args:
            calling_class (BaseTestCase): Instance of the class that called this method.  Must inherit BaseTestCase
                (not necessarily directly) e.g. delete_from_instrument(self, "ERROR")
            expect_error (str): The instrument error expected in response to the OPR ADD Command, or blank if OK_STATUS
                is expected.
        Raises:
            FreyaOutputError if the wait_for_serial_output method fails
        """
        command = operator_add(
            self.username, self.password, self.salutation, self.forename, self.initials, self.surname,
            self.role, self.pw_expiry_day, self.pw_expiry_month, self.pw_expiry_year)
        # Only add the operator if it hasn't already been added.  This check could be removed
        if not self._isOnInstrument and not expect_error:
            calling_class.wait_for_serial_output(
                wait_for_value=OK,
                timeout=5,
                wrapped_command=command,
                error_condition=ERROR,
                test_step=True
            )
            self._isOnInstrument = True
        elif self._isOnInstrument and not expect_error:
            calling_class.logging.info("*** Operator has already been added on the instrument, ADD command not sent")
        else:
            opr_add_error = "LOG: Error adding operator {}".format(self.username)
            serout = calling_class.wait_for_serial_output(
                wait_for_value=opr_add_error,  # Wait for this particular operator error message
                timeout=5,
                wrapped_command=command,
                error_condition=OK,
                test_step=True
            )
            assert expect_error in serout, "*** Assertion Error: {} was expected but not in log".format(expect_error)
            calling_class.logging.info("*** serout for opr add error: {} \n **********".format(serout))

    def delete_from_instrument(self, calling_class, expected_serout=OPR_REMOVE_MSG):
        """ Method to add this operator to the instrument using OPR ADD command
        Args:
            calling_class (BaseTestCase): Instance of the class that called this method.  Must inherit BaseTestCase
                (not necessarily directly) e.g. delete_from_instrument(self, "OK_STATUS")
            expected_serout (str): The string expected in response to the OPR DEL Command, or blank if OK_STATUS
                is expected.
        Returns:
            True if the operator was deleted successfully, False if not.
        """
        # Only delete from instrument if operator has been added.  This check could be removed.
        if self._isOnInstrument:
            deletion_success = delete_single_operator(calling_class, self.username, expected_serout=expected_serout)
            if deletion_success:
                self._isOnInstrument = False
                return True
            else:
                calling_class.logging.info("*** ERROR: Tried to delete operator but failed")
                return False
        else:
            calling_class.logging.info("*** Operator hasn't been added on the instrument, DEL command not sent")
            return False
