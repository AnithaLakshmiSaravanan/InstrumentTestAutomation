""" Convenience package to get a pre-configured logging object.

In your code, import this package then simply use the logging functions:

    fcilog.debug(message)
    fcilog.info(message)
    fcilog.warning(message)
    fcilog.error(message)

There is also a debug-level function for dumping data

    fcilog.dump(data)

The default log level is INFO

This can be adjusted by providing an environment variable
    FREYACI_LOG_LEVEL

or in-code by calling fcilog.setLevel()

!! Logging To A File:

Upon importing fcilog , immediately use fcilog.setLogFile(filename)
This can only be done once, subsequent attempts will raise a
  fcilog.LoggerConfigException
"""

from __future__ import absolute_import
import os
import logging
import pprint

DEBUG = logging.DEBUG
INFO = logging.INFO
WARNING = logging.WARNING
ERROR = logging.ERROR

__freyaci_logger = None
__freyaci_logger_handler = None
__pretty = pprint.PrettyPrinter(indent=2)

__log_file_name = None

def setLogFile(filename):
    # TODO
    # Using logging.basicConfig() in its base form, only
    #   one attempt at setting the file will have sane effects.
    # This code prvents multiple calls to reconfigure file,
    #   but ideally should just switch file

    global __log_file_name

    if __freyaci_logger is None:
        __log_file_name = filename
        __createLogger(filename)
        return

    if __log_file_name:
        raise LoggerConfigException("Logging is already being written to '{fname}'.".format(fname=__log_file_name) )
    else:
        raise LoggerConfigException("Logging has already started and can no longer be directed to a file.")

def setLevel(level):
    """ Activate a new logging level
    """
    _ = __getLogger()

    __freyaci_logger.setLevel(level)
    __freyaci_logger_handler.setLevel(level)

def dump(data):
    logger = __getLogger()
    logger.debug(__pretty.pformat(data))

def debug(message):
    __getLogger().debug(message)

def info(message):
    __getLogger().info(message)

def warning(message):
    __getLogger().warning(message)

def error(message):
    __getLogger().error(message)

def __getLogger():
    if __freyaci_logger == None:
        __createLogger()

    return __freyaci_logger

def __createLogger(filename=None):
    global __freyaci_logger
    global __freyaci_logger_handler

    format_string = '%(asctime)s | %(message)s'

    if filename:
        logging.basicConfig(filename=filename, format=format_string)

    level = __get_string_log_level(os.getenv("FREYACI_LOG_LEVEL", "INFO"))

    __freyaci_logger = logging.getLogger("freyaci")
    __freyaci_logger_handler = logging.StreamHandler()
    setLevel(level) # MUST be called after setting the __freyaci_logger* variables, else infinite recursion!

    formatter = logging.Formatter(format_string)
    __freyaci_logger_handler.setFormatter(formatter)

    __freyaci_logger.addHandler(__freyaci_logger_handler)


def __get_string_log_level(level):
    if level == "DEBUG":
        return DEBUG
    elif level == "INFO":
        return INFO
    elif level == "WARNING":
        return WARNING
    elif level == "ERROR":
        return ERROR
    else:
        raise ValueError("'{level}' is not a recognised log level".format(level=level))


class LoggerConfigException(Exception):

    def __init__(self, message):
        Exception.__init__(self, message)
