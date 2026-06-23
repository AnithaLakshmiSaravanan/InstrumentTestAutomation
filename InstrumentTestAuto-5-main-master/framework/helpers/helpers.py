'''
Created on 19 Jun 2018

@author: jgf
'''
from __future__ import absolute_import
import signal
import threading


class Command_TimeOut():
    def __init__(self, seconds=10):
        # If value is zero, prevents timeout from triggering.
        # (cast as float to prevent rounding and ensure proper equality check)
        if float(seconds) == 0.0:
            seconds = 0.1

        self.seconds = seconds
        self.timed_out = False
        self._timer = None
        self._use_signal = all((
            hasattr(signal, 'SIGALRM'),
            hasattr(signal, 'ITIMER_REAL'),
            hasattr(signal, 'setitimer'),
        ))

    def _mark_timed_out(self):
        self.timed_out = True

    def handle_timeout(self, _signum, _frame):
        self._mark_timed_out()

    def __enter__(self):
        self.timed_out = False
        if self._use_signal:
            signal.signal(signal.SIGALRM, self.handle_timeout)  # @UndefinedVariable
            signal.setitimer(signal.ITIMER_REAL, self.seconds)  # @UndefinedVariable
        else:
            self._timer = threading.Timer(self.seconds, self._mark_timed_out)
            self._timer.daemon = True
            self._timer.start()
        return self

    def reset(self):
        self.timed_out = False
        if self._use_signal:
            signal.setitimer(signal.ITIMER_REAL, self.seconds)  # @UndefinedVariable
        else:
            if self._timer is not None:
                self._timer.cancel()
            self._timer = threading.Timer(self.seconds, self._mark_timed_out)
            self._timer.daemon = True
            self._timer.start()

    def __exit__(self, _type, _value, _traceback):
        if self._use_signal:
            signal.setitimer(signal.ITIMER_REAL, 0)  # @UndefinedVariable
        elif self._timer is not None:
            self._timer.cancel()


class TimeoutError(Exception):

    def __init__(self, msg, log_obj, power_off):
        super(TimeoutError, self).__init__()

        if not power_off:
            #_clean_up()    ==== Probably not a good idea to close the serial comms at this point
            log_obj.error('TimeoutError')
            log_obj.info(msg)
            assert False, msg
        elif power_off:
            msg = 'Power off timed out shutting down anyway'
            log_obj.info(msg)


class FreyaOutputError(Exception):
    pass


class FreyaConnectError(Exception):
    pass


def _clean_up():
    _threads = threading.enumerate()
    if len(_threads) > 1:

        for _thread in _threads:

            if '_ThreadedComms' in str(_thread):
                _thread.reading.set()
                _thread.join()

            if 'RingBuffer' in str(_thread):
                _thread.test_running = False
                _thread.join()


class singleton(object):
    
    __instance = None          # this code makes the device a singleton. 
    __initialised = False
    
    def __new__(cls):
        if cls.__instance is None:
            cls.__instance = object.__new__(cls)
        return cls.__instance
    
    def __init__(self):
        if self.__initialised: return False
        self.__initialised = True
        return True

    def __exit__(self, _type, _value, _traceback):
        self.cleanup()

    def cleanup(self):
        pass
