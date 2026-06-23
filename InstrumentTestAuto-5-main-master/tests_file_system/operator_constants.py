"""
Created on 15 August 2019

Constants for the usage of operator add/delete tests

@author: PS
"""

from __future__ import absolute_import
from framework.config.system import CONFIG

# Messages and errors
OK = CONFIG.get('INSTRUMENT_MESSAGES', 'OK_STATUS')
MAX_OPERATORS = 1000
MAX_OPERATORS_REACHED_ERROR = CONFIG.get('INSTRUMENT_MESSAGES', 'MAX_OPERATORS_REACHED_ERROR')
OPR_FS_FAILURE = CONFIG.get('INSTRUMENT_MESSAGES', 'OPR_FS_FAILURE')
OPR_NOT_ALLOWED_ERROR = CONFIG.get('INSTRUMENT_MESSAGES', 'OPR_NOT_ALLOWED_ERROR')
OPR_NOT_FOUND_ERROR = "ERROR_OPERATOR_ENTRY_NOT_FOUND"
OPR_REMOVE_MSG = "Operator password remove for "

# usernames
MANUFACTURING = 'lumiramfg'
ADMIN = 'admin'
USER = 'user'
SINGLE_OP_USERNAME = 'username'
DEFAULT_OPERATORS = [MANUFACTURING, ADMIN, USER]

