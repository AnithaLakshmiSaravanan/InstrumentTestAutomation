'''
Created on 13th May 2020

Program to extract test logs and save
each test in a new file with its test name.

1. Download the test artifacts from the Jenkins test job you
are interested in.
2. Open the zip folder downloaded and extract the full_log.log file.
3. Open the full_log.log file and save as x_testing.txt where x stands
   for the test folder on the Jenkins job under x_testing folder.

USAGE:
python extract_all_test_logs.py --log x_testing/x_testing.txt

@author: TP
'''

from __future__ import absolute_import
from __future__ import print_function
import argparse

# construct the argument parse and parse the arguments
ap = argparse.ArgumentParser()
ap.add_argument("-l", "--log", required=True,
    help="path to log file")
args = vars(ap.parse_args())

log_path = args["log"]

setup_done = False
test_done = False

# Setup start and setup completed search strings
setup_start = ": setup_class() ------------------------"
setup_completed = "INFO - setup_class completed"

# Search string for start of new test
start_test_search = ".test_"
stop_search = "teardown_class completed"

test_failure_string = "ct.timed_out waiting for:"
skip_hardware_timeout_string = "Hardware Init Complete"

test_count = 0
test_fail_count = 0
test_name_previous = ""

my_lines = []                                # Declare an empty list.
with open (log_path, 'rt') as myfile:    	 # Open log_path for reading text.
    for myline in myfile:                    # For each line in the file,
        my_lines.append(myline.rstrip('\n')) # strip newline and add to list.

data = iter(my_lines)
try:
	while True:
		while not setup_done:
			line = next(data)
			if setup_start in line:
				# Get the setup with MCU number, CPLD and Hardware being tested on.
				setup_lines = []
				print("Found setup start")
				setup_lines.append(line)
				
				while setup_completed not in line:
					line = next(data)
					line = line.strip()
					setup_lines.append(line)
					
				print("Setup Completed")
				setup_done = True
				
		while not test_done:
			error_lines = []
			line = next(data)
			if start_test_search in line:
				if "None" in line:
					# Extract the appropriate test name from line.
					tests = line.split('.')
					test_name = tests[4]
				else:
					# Extract the appropriate test name from line.
					tests = line.split('.')
					test_name_str = tests[2]
					test_name = test_name_str.split(' : ')[1]
				print("Found test " + test_name)
				
				# Create new file with the appropriate test name
				test_file = test_name + ".txt"
				if test_name == test_name_previous:
					file1 = open(test_file, "a")
				else:
					file1 = open(test_file, "w+")
				
				test_name_previous = test_name
				
				for setup_line in setup_lines:
					# Add setup for the test at the start of the file
					file1.write(setup_line + "\n")
				
				file1.write(line + "\n")
				
				while stop_search not in line:
					line = next(data)
					line = line.strip()
					file1.write(line + "\n")
					if test_failure_string in line:
						if skip_hardware_timeout_string not in line:
							error_message = line.split('=')[1]
							if error_message not in error_lines:
								error_lines.append(error_message)
								print(error_lines)
								print(test_name + " Failed")
								print("Failed waiting for: " + error_message)
								test_fail_count += 1
				
				test_count += 1
				test_done = True
				file1.close()
		
		setup_done = False
		test_done = False
				
except StopIteration:
	#End of the data
	pass

print("Total number of tests in log file: " + str(test_count))
print("Total numer of failed tests in log file: " + str(test_fail_count))
