"""
Created on 14 Aug 2017

@author: jgf


Deals with all GPIO settings provides interface for hardware to PI GPIO
"""
from __future__ import absolute_import
import os

from framework.config.system import CONFIG
from framework.logger.logger import get_logger

FILE_LOCATION = os.path.join(CONFIG.log_location, __name__ + '.log')
LOGGING = get_logger(
    __name__,
    file_location=FILE_LOCATION)
