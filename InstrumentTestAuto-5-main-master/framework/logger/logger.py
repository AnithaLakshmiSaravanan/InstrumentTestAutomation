'''
Created on 14 Aug 2017

@author: jgf

deals with logger handlers and verbosity
'''

from __future__ import absolute_import
import os
import sys
import logging.handlers


LOG_LOCATION = '../logs/'
RAW_LOG = 'full_log.log'


class _RemoveErrorFilter(logging.Filter):
    """This filter will stop all but warnings and below from emitting

    It is used on stdout to strip duplicate error messages

    """

    def filter(self, rec):
        return rec.levelno < logging.ERROR


def add_stream_handler(logger, stream, stream_level=logging.INFO, stream_formatter=None, stream_filter=None):
    if stream_formatter is None:
        stream_formatter = logging.Formatter('%(message)s')
    
    new_handler = logging.StreamHandler(stream=stream)
    new_handler.setLevel(stream_level)
    new_handler.setFormatter(stream_formatter)
    
    if stream_filter is not None:
        new_handler.addFilter(stream_filter)
    
    logger.addHandler(new_handler)
    return new_handler


def remove_stream_handler(logger, handler):
    super(logging.StreamHandler, handler).flush()
    logger.removeHandler(handler)


def get_logger(name="root", logfile_level=logging.DEBUG, console_level=logging.INFO, error_level=logging.ERROR,
               file_location=RAW_LOG):
    """

    Pre Configured Common Logging Method

    import 'get_logger' to use Common Logging Method.


    :usage:

    .. code-block:: python

        from framework.config.system import CONFIG
        FILE_LOCATION = os.path.join(CONFIG.log_location, __name__ + '.log')
        LOGGING = get_logger( __name__,file_location=FILE_LOCATION)

    .. note::

        Be aware that 'ch' sys.stdout will not display errrors
        they are sent to 'eh' sys.stderr

    """

    log_location = "./" if os.path.isdir("./framework") else "../"
    logs_folder = '{}logs'.format(log_location)
    
    if not os.path.isdir(logs_folder):
        os.makedirs(logs_folder)

    file_location = os.path.join(logs_folder, file_location)
    full_log_location = os.path.join(logs_folder, RAW_LOG)

    # create the root logger
    _logger = logging.getLogger(name)
    # set base logging level
    _logger.setLevel(logging.DEBUG)

    # create formatter and add it to the handlers
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    console_formatter = logging.Formatter('%(message)s')
    file_formatter =  logging.Formatter(
        '%(asctime)s - %(levelname)s - %(message)s')

    # create error handler stream
    _error_handler = add_stream_handler(_logger, sys.stderr,
                                        stream_level=error_level,
                                        stream_formatter=formatter)

    # create console handler for general output stdout
    # this handler is filtered to remove errors and above
    # can be set via 'console_level' param
    _console_handler = add_stream_handler(_logger, sys.stdout,
                                          stream_level=console_level,
                                          stream_formatter=console_formatter,
                                          stream_filter=_RemoveErrorFilter())

    full_log = logging.FileHandler(full_log_location)
    full_log.setFormatter(formatter)
    _logger.addHandler(full_log)

    # create file handler which logs event messages
    # can be set to 'logfile_level' param
    # TODO From Config
    # the logs are numbered and the latest log is always
    # the lowest or no number
    file_handler = logging.handlers.RotatingFileHandler(file_location,
                                                        maxBytes=2097152,
                                                        backupCount=5,
                                                        delay=1 )
    file_handler.setLevel(logfile_level)
    file_handler.setFormatter(file_formatter)
    _logger.addHandler(file_handler)

    # add the handlers to logger
    _logger.debug("created logger: " + str(_logger))
    return _logger
