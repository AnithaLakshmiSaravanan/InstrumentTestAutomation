""" Bug Investigation Pipe Script Core Processor

A bug investigation pipeline can receive a script, which itself can be annotated
with actions. Each BIP Script line comprises of an optional meter command, followed by an optional directive

    # A meter command without a directive
    SPECTRO_SCAN_SELF_TEST

    # A meter command, with an associated directive
    FAN #! extract_fan FAN_TEMP
    HTR #! extract_htr HTR_TEMP

    # A directive on its own
    #! csv_write FAN_TEMP HTR_TEMP

When a BipScript object is initialized with an annotated script and a test_case instance, it is checked for support:

* Meter commands must exist in the framework.investigator.command_responses module
* A directive specifically is a call to the supplied test_case's method of the same name

A directive method will always receive a loop number, the raw data of its associated command (if any), and any number of options (as specified in the script)

The generic signature for a directive method is recommended to be:

    def handler_function(self, i, raw_data, *args):
        ...

"""

from __future__ import absolute_import
import re
from shlex import split as tokenize

from framework.investigator import command_responses
from framework.util.line_parser import LineParser


class BipScript:
    """ Representation of a BIP script sequence

    Provides validation of each line against both the supplied test case object, as well as the command responses registry

    Manages the sequential execution, and calling the directives supllied on the command
    """
    def __init__(self, script_string, test_case):
        self._test_case = test_case

        lines = [L.strip() for L in re.split("\r\n|\r|\n", script_string)]
        self._commands = []

        for line in lines:
            if line:
                try:
                    self._commands.append(BipScriptCommand(line))
                except ValueError:
                    pass
        self._validate()


    def _validate(self):
        missing_items = []

        for tokens in self._commands:
            cmd,args = tokens.get_meter_command()
            if cmd:
                try:
                    command_responses.lookup(cmd, args)
                except KeyError:
                    missing_items.append("{}: {}".format("METER_CMD"," ".join(tokens)))


            cmd,args = tokens.get_directive_command()
            if cmd:
                try:
                    self._test_case.__getattribute__(cmd)
                except AttributeError:
                    missing_items.append("{}: {}".format("DIRECTIVE"," ".join(tokens)))

        if missing_items:
            raise AttributeError("Lines missing definitions:\n{}".format('\n'.join(missing_items)))


    def execute(self, repeat=1, count_from=0):
        end_at = count_from + repeat
        for iteration in range(count_from+1, end_at+1):
            for command in self._commands:
                raw_lines = ""

                cmd,args = command.get_meter_command()
                if cmd:
                    command_string = ["INS", cmd]
                    command_string.extend(args)
                    command_string = " ".join(command_string)

                    responses = command_responses.lookup(cmd, args)

                    raw_lines = self._test_case.wait_for_serial_output(wrapped_command=command_string, **responses)
                
                cmd,args = command.get_directive_command()
                if cmd:
                    assert raw_lines, "No data obtained for step , cannot run directive: '{step_line}'".format(step_line=command)

                    handler = self._test_case.__getattribute__(cmd)
                    handler(iteration, LineParser(raw_lines), *args)

# ==========================================

class BipScriptCommand(list):
    """ Tokenized representation of a BIP script command

    Performs access to meter command and directive command portions of any given command line
    """

    def __init__(self, command_line):
        tokens = tokenize(command_line)

        if "#" in tokens:
            i = tokens.index("#")
            tokens = tokens[:i]

        if not tokens:
            raise ValueError("Command line cannot be empty")

        list.__init__(self, tokens)

        try:
            directive_idx = tokens.index("#!")
        except ValueError:
            directive_idx = len(tokens)

        self._meter_command = tokens[:directive_idx]
        self._directive = tokens[directive_idx+1:]

        if not any([self._meter_command, self._directive]):
            raise ValueError("Neither meter command nor directive were supplied: {}".format(tokens))


    def get_meter_command(self):
        if self._meter_command:
            return (self._meter_command[0], self._meter_command[1:])
        return (None,None)


    def get_directive_command(self):
        if self._directive:
            return (self._directive[0], self._directive[1:])
        return (None,None)
