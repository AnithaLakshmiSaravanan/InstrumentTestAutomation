"""
Created on 09 September 2019

Constants for the usage of QC policy tests

@author: PS
"""
# pylint: disable=import-error
from __future__ import absolute_import
from framework.config.system import CONFIG

# Messages and errors
HARDWARE_INIT_COMPLETE = CONFIG.get('INSTRUMENT_MESSAGES', 'HARDWARE_INIT_COMPLETE')
OK = CONFIG.get('INSTRUMENT_MESSAGES', 'OK_STATUS')
ERROR_BAD_ARGS = CONFIG.get('IMMUNO_CONSTANTS', 'ERROR_BAD_ARGS')

# Policy data file
QC_TABLE = '\\qc\\qc.dat'

# Status messages
VALID_STATUS_MESSAGE = "Overall QC status is VALID"
INVALID_STATUS_MESSAGE = "Overall QC status is INVALID"
ERROR_STATUS_MESSAGE = "Overall QC status is ERROR"

# QC solution constants
MAXM_SOLN_NUM = 5
PASS = 0
FAIL = 1
TIME_INTERVAL_MAX = 99
TOT_MAXM_LOTS = 100
RESULT_PARAM_STATE_ACCEPTED = 0
IS_QUALITATIVE = 1
IS_NOT_QUALITATIVE = 0

MANAGEMENT_BY_TYPE = 0
BASIS_MANDATORY_OVERRIDE = 3


# Test defaults
RANDINT_RANGE = (101, 10000000)
QC_BASIS = "Basis"
QC_REQUIRE_AFTER_NEW_LOT = "RequireLot"
QC_N_TYPE = "RequireAfterN"
QC_N_VALUE = "nValue"
QC_MANAGEMENT = "Management"
QC_SETTINGS_BASIS = (QC_BASIS, 2)
QC_SETTINGS_REQUIREAFTERLOT = (QC_REQUIRE_AFTER_NEW_LOT, 1)
QC_SETTINGS_N_TYPE = (QC_N_TYPE, 1)
QC_SETTINGS_N_VALUE = (QC_N_VALUE, 20)
QC_SETTINGS_MANAGEMENT = (QC_MANAGEMENT, 1)
QC_SETTINGS_TEST_ID_1 = (1, 0, 0)
QC_SETTINGS_TEST_ID_2 = (2, 0, 0)

DAY = 24 * 60 * 60
INTER_RECORD_SLEEP = 0.1  # Time to sleep between two consecutive additions of records


