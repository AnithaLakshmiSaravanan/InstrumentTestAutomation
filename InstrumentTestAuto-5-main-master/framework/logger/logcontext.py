""" Context-managed object for temporarily adding a filter to a log utility, for gathering lines that match a pattern.

This allows defining multiple filters that will do the work of extracting all data as it comes through, across
multiple calls to wait_for_serial, or any activity that produces logging in the targeted logger.


    from framework.logging.logcontext import (LogExtractor,
                                              SerialLogMatchFilter,
                                              SerialLogContentFilter)

    ...

    # An extractor specifically concerned with the target data
    filter1 = SerialLogMatchFilter( _pattern )
    filter2 = SerialLogContentFilter( ["word", "phrase", ...] )
    ...
    output_extractor = LogExtractor([filter1, filter2, ...])

    # A separate extractor concerned with detecting any warnings
    #  that might be raised during the execution
    warn_filter = SerialLogContentFilter("WARN")
    warn_extractor = LogExtractor(warn_filter)

    with output_extractor, warn_extractor:
        # Multiple instances of wait_for_serial will be collected in one go

        self.wait_for_serial_output( ... )
        ...
        self.wait_for_serial_output( ... )
    
    do_other_stuff()
    
    with output_extractor, warn_extractor:
        # Any log extractor(s) can be re-used
        self.wait_for_serial_output( ... )

    # Get all lines of log output (may contain extra lines)
    output_data = output_extractor.matched_log_lines()

    # Get only the log output lines that contain the string "WARN"
    warn_data = warn_extractor.matched_log_lines(lambda L: "WARN" in L)

    # ... and now do stuff with output_data and warn_data


NOTE: an extractor's data returned will include the chunks of LOG output intercepted, and any contextual data (lines above and below a match)
This is inherent in the matching architecutre of a log filter, which decides to include/exclude the whole log message it is given to filter,
whether the message be a single line, or a multi-line chunk of meter output.

For this reason, `<extractor>.matched_log_lines(filter_f)` is provided to supply a further per-line filter.
 A defined `filter_f(log_message)` function must return True or False, to retain the line, or not, respectively.


# LogExtractor and LogReactor

The LogExtractor assumes liens are being collected, and store these internally to itself. It provides a ".clear()" method,
 to clear any accumulated data; and a `matched_log_lines(filter_f)` method to get (and filter) any accumulated lines.


The LogReactor class is a more general-purpose construct. With this, you can implement filters of any kind, and most notably, you can supply
 your own handler.
 
Such a handler needs to subclass `logging.Handler` and implement an `emit(self, record)` method where `record` is a
 log record, with a `message` property containing the relevant log string data.

What you actually do in the `emit()` method can be anything - set GPIOs, do fluid moves, activate strip LEDs, use a web API to order a pizza...


    class FmovHandler(logging.Handler):
        def emit(self, record):
            params = _get_fmove_parameters(record.message)
            # ... do some fluid move simulation ....

    with LogReactor(SerialLogMatchFilter("^FMOV"), FmovHandler()) as fmov_reactor:
        self.execute_LCF_file()


WARNING: do not implement "sleep" operations or block execution inside a filter handler, as this may block execution of the main script
"""

from __future__ import absolute_import
import re
import logging
import itertools

from framework.util import system
from framework.logger.logger import get_logger


DEFAULT_LOG_TARGET = "framework.test.test"
# Recursive matching can occur when a logger logs to a log it is watching
# Write to our own specific log.
LOG = get_logger("framework.logging.logcontext")

# Generic collector handler

class SerialLogCollectorHandler(logging.Handler):
    """ Handles log messages so that we can inspect log debug messages.
    """

    def __init__(self):
        super(SerialLogCollectorHandler, self).__init__()
        self.collector = []


    def emit(self, record):
        """ Called if any filter on this handler determines that the record should be kept
        """
        self.collector.append(record.message)


    def clear(self):
        self.collector = []


# Filters

class SerialLogMatchFilter(logging.Filter):
    """ Filter to capture any log message that matches a regex pattern.
    """

    def __init__(self, pattern):
        # Python regex gotcha - by default matches from the beginning of the line
        # ensure the pattern can be found in any part of the record
        # if the pattern starts with "^", our prefix is automatically nullified.
        self.pattern = ".*"+pattern


    def filter(self, record):
        all_lines = system.split_lines(record.message)
        for message_line in all_lines:
            if re.match(self.pattern, message_line):
                LOG.info("SerialLogMatchFilter: matched {} in\n{}".format(message_line, all_lines))
                return True


class SerialLogContentFilter(logging.Filter):
    """ Filter to capture any log message that contains any of the specified strings.
    """

    def __init__(self, seek_strings):
        self.seek_strings = seek_strings


    def filter(self, record):
        return any([sought in record for sought in self.seek_strings])



class LogReactor(object):

    def __init__(self, log_search_filters, target_logger=DEFAULT_LOG_TARGET, handler_class=logging.Handler):
        """ Create a log extractor for the specified log_search_filter

        log_search_filter is a filter as required by the `logging` Python utility

        It is an object that must have a callable `filter(record)` that
         returns True or False, where true indicates that the record is to be kept.
        
        @param log_search_filters : list[logging.Filter] - a list of filters to apply to the logging output

        @param target_logger : the specific logger to attach the filtering to

        @param handler_class: a class definition to instantiate as the log handler
        """
        if isinstance(log_search_filters, logging.Filter):
            log_search_filters = [log_search_filters]
        
        for F in log_search_filters:
            assert isinstance(F, logging.Filter), "An object passed in is not a logger.Filter object:\n{}".format(F)
        
        assert issubclass(handler_class, logging.Handler), "ClassDef {} in handler_class is not a instance of logging.Handler".format(handler_class.__name__)

        self.__serial_logger = logging.getLogger(target_logger)

        self._serial_logger_handler = handler_class()
        [self._serial_logger_handler.addFilter(f) for f in log_search_filters]
    

    def __enter__(self):
        """ On entering the context, assign the handler.

        A context object can be created in advance, and only enter context later,
         so we defer to here for actually hooking in to the logger
        """
        self.__serial_logger.addHandler(self._serial_logger_handler)

        # This actually provides the context object
        #  used in "with LogExtractor(...) as extractor:"
        return self


    def __exit__(self, *args):
        """ Cleanup after context is exited

        Don't leave old filters attached to pile up.
        """
        self.__serial_logger.removeHandler(self._serial_logger_handler)


    def __del__(self):
        """ Close the handler altogether on object destruction

        Happens when the object is out of scope. Allows re-use of the context object.
        """
        self._serial_logger_handler.close()


class LogExtractor(LogReactor):

    def __init__(self, log_search_filters, target_logger=DEFAULT_LOG_TARGET, handler_class=SerialLogCollectorHandler):
        super(LogExtractor, self).__init__(log_search_filters, target_logger, handler_class)


    def clear(self):
        """ Clear the set of log lines so far matched.

        Used for refreshing the context in the middle of a run.
        """
        self._serial_logger_handler.clear()
    

    def matched_log_lines(self, filter_f=None):
        """ Return list of log lines matched so far.

        A callable filter function "filter_f(log_line)" is passed a single message line, and should return a value that
         evaluates True or False. If it evaluates to True, the line is included in the returned data,
         else the line is excluded.

        @param filter_f : callable, applied to each line to check whether to include it. By default, all lines are included
        """      
        message_line_sets = [system.split_lines(message)
            for message in self._serial_logger_handler.collector]
        all_lines = itertools.chain(*message_line_sets)
        if not filter_f:
            filter_f = lambda L: True # include every line
        result = [line for line in all_lines if filter_f(line)]
        
        return result
