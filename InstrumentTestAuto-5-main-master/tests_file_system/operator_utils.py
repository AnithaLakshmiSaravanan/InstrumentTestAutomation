"""
Created on 15 August 2019

Helper module containing utilities for operator tests

@author: PS
"""
from __future__ import absolute_import
import re

from framework.application.application import operator_add, operator_delete, operator_list, operator_print
from framework.test.test import BaseTestCase
from tests_file_system.operator_constants import ADMIN, MANUFACTURING, OK, SINGLE_OP_USERNAME, USER, \
    OPR_NOT_ALLOWED_ERROR, OPR_NOT_FOUND_ERROR, OPR_REMOVE_MSG


def list_operators():
    """
    list the existing operators
    Returns:
        The list of operator usernames from 'opr list'
    """
    serialout = BaseTestCase.wait_for_serial_output(
        wait_for_value=OK,
        timeout=20,
        wrapped_command=operator_list())
    pattern = r"(?<=LOG:   )(:?.+)"
    return re.findall(pattern, str(serialout))


def print_operator(username):
    """
    Prints the operator details for the operator 'username'
    Args:
        username (str): The username of the operator
    Returns:
        The serial output for the command 'opr print username'
    """
    return BaseTestCase.wait_for_serial_output(
        wait_for_value=OK,
        timeout=5,
        wrapped_command=operator_print(username)
    )


def add_single_operator(expected_serialout=OK):
    """
    Adds a single operator with default values and verifies the expected serial output is returned.

    Args:
        expected_serialout (str): The expected value that should be present in the serial output

    Raises:
        AssertionError when the expected text is not present in the output
    """
    command = operator_add('username', 'password', 'Ms', 'forename', 'F', 'surname', 'user', 30, 12, 2035)

    out = BaseTestCase.wait_for_serial_output(
        wait_for_value=expected_serialout,
        timeout=5,
        wrapped_command=command
    )
    assert expected_serialout in out


def delete_single_operator(calling_class, username=SINGLE_OP_USERNAME, expected_serout=OPR_REMOVE_MSG):
    """
    Deletes a single operator
    Args:
        calling_class (BaseTestCase): Pass in the instance of the class that called this method.  Must inherit BaseTestCase
            (not necessarily directly) e.g. delete_from_instrument(self, "OK_STATUS")
        username (str): The username of the operator to be deleted
        expected_serout (str): The expected value that is in the serial output
    Returns:
        The serial output from running 'opr del username' command
    """
    errors = [OPR_NOT_ALLOWED_ERROR, OPR_NOT_FOUND_ERROR]

    if expected_serout == OPR_REMOVE_MSG:
        expected_serout = OPR_REMOVE_MSG + username
    serout = calling_class.wait_for_serial_output(
        wait_for_value=expected_serout,
        wrapped_command=operator_delete(str(username)),
        error_condition=errors
    )

    calling_class.logging.info("*** serout for opr del: {} \n **********".format(serout))
    return serout


def delete_operators(calling_class, usernames):
    """
    Deletes a number of operators. A convenient function to delete a number of operators when the number is provided
    the username goes from 0 up to the number.
    Args:
        calling_class (BaseTestCase): Pass in the instance of the class that called this method.  Must inherit BaseTestCase
            (not necessarily directly) e.g. delete_from_instrument(self, "OK_STATUS")
      usernames (list of str): List of usernames to be deleted
    Raises:
        AssertionError is raised if an operator can't be deleted for any reason
    """
    for name in usernames:
        delete_single_operator(calling_class, name)


def check_default_operators():
    """
    Check if all the default operators are present

    Raises:
        AssertionError if any of the default users are not present
    """
    out_value = list_operators()
    BaseTestCase.logging.info(out_value)
    assert MANUFACTURING in out_value, "{} must be a default operator, but is missing".format(MANUFACTURING)
    assert USER in out_value, "{} must be a default operator, but is missing".format(USER)
    assert ADMIN in out_value, "{} must be a default operator, but is missing".format(ADMIN)
