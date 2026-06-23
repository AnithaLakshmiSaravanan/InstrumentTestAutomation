# -*- coding: utf-8 -*- 

""" Common extractors for Bug Investigation Pipeline scripts

The class BipExtractor should be sublassed by the test case, to provide its methods as directives.


    class MyTestCase(BaseTestCase, BipExtractor):
        
        def __init__(self):
            BaseTestCase.__init__(self)
            BipExtractor.__init__(self, "my/csv/path.csv")

    ...


This allows the script supplied to BipScript to use any of BipExtractor's methods as directives

(See framework.investigator.bipscript for notes on directives)

Supplied directives:

* retain_idx SOURCE IDX_LIST [DESTINATION]

Inherited directives:

* csv_write_data DATA ... - writes raw CSV data
"""

from __future__ import absolute_import
import os

from framework.investigator import csv_writer, data_store


class BipExtractor(csv_writer.CsvWriter, data_store.DataStore):

    def __init__(self, csv_path="$WORKSPACE/bug_investigation_data.csv"):
        csv_writer.CsvWriter.__init__(self, csv_path)
        data_store.DataStore.__init__(self)


# =======================
# Utility directives


    def retain_idx(self, _i, _d, source_name, indices, dest_name=None):
        """ Directive to retain only values at certain indices from a given named source

        If destination name is specified, stores the result there ; else stores the result back to the source name.

        e.g.

            FAN #! extract_fan FAN_TEMPS

            # Get FAN_TEMPS[2] and store it in ECHEM_TEMP:
            #! retain_idx FAN_TEMPS 2 ECHEM_TEMP

            # Store the rest without the echem temp back in FAN_TEMPS
            #! retain_idx FAN_TEMPS 0,1,3
        

        @param _i - unused

        @param _d - unused

        @param source_name: str - the source store to get values from

        @param indices : str - a list of comma-separated integers

        @param dest_name : str - where to store the retained indices. If not supplied, retained indices are stored back to the source name
        """
        if not dest_name:
            dest_name = source_name

        data = self.store(source_name)
        new_data = [data[int(i)] for i in indices.split(",")]

        self.store(dest_name, new_data)


    def csv_write_message(self, _i, _d, *tokens):
        """ Directive for writing a message to the CSV file

        Each token is written out in its own CSV cell

        Var-names starting with '$' are expanded from environment variables

        Var-names within '{' and '}' are extrapolated from stored data

        e.g.

            #! csv_write_message "Loops done: $LOOPS_DONE" "Fan speed {FAN_SPEED}" "ECHEM temp {ECHEM_TEMP}"

        could produce CSV row data such as:

            Loops done: 1234,Fan speed 12828,ECHEM temp 24.0
        """
        msg = []
        for t in tokens:
            t = os.path.expandvars(t)
            t = t.format(**self.get_store_data())
            msg.append(t)

        self.csv_write_data(_i, _d, *msg)

# ==================================
# Generic extraction directives

    def extract_fan(self, _i, data, name):
        """Extract fan data

        Stores 4 temperatures in $name

        Example output (1.26.0.b4ea562.RC4):

        >>> INS FAN
        RSP:{TYPE:FAN, STATUS:OK_STATUS, PAYLOAD:{
        Fan speed = 12828 RPM
        Fan controller internal temperature =     38.3 °C
        Fan controller external (CPLD) temperature = 24.1 °C
        Fan controller external (ECHEM) temperature = 24.0 °C
        Fan controller external (SPARE) temperature = -128.0 °C}}
        LOG: MEAS_STATE_IDLE
        """
        # Should be a list of 4 values, given the above example output
        self.store(name, data.match(r"=\s+([0-9.]+)\s*°C", group=1) )


    def extract_htr(self, _i, data, name):
        """ Extract the temperatures from a HTR command

        Stores two temperatures in $name :
        - "Target Temp" and "Temperature" from the single "Target Temp" line

        Example output (1.26.0.b4ea562.RC4):

        >>> INS HTR

        HEATER: DEBUG - Target Temp: 36.00degC 	 Temperature: 24.95degC
        HEATER: DEBUG - Heater On  : 0
        HEATER: DEBUG - Current PWM: 100.000000
        HEATER: DEBUG - K1 : 102.400002     K2 99.300003   K3 0.000000
        HEATER: DEBUG - Error : 1.000degC  Max Temperature : 50.0degC
        HEATER: DEBUG - Calibration Offset: -3.661000   Slope: 1.140000

        RSP:{TYPE:HTR, STATUS:OK_STATUS, PAYLOAD:{}}
        """
        # Only interested in the line that has this string
        data = data.find("Target Temp")
        temperatures = data.match("([0-9.]+)degC", group=1)

        self.store(name, temperatures)
