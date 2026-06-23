"""
campaign_runner.py
Purpose:      Parses .csv file containing test script names and associated tags. Executes appropriate tests, given
              tags and stores the results.
Usage:        See python campaign_runner.py --help for options
              e.g. python campaign_runner.py --base-path=. --campaign-file "campaign.csv" -i "HEATER" -e "WIP"
Dependencies: Nose testing requires the rednose plugin
Output:       Report summary of test verdict (test_summary.csv) and logs in workspace/logs/
"""


import argparse
import cmd
import csv
from datetime import datetime
import logging
from os import path
import os
import re
import shlex
import shutil
import sys
import subprocess
import sys

EXIT_CODE_OK = 0
EXIT_CODE_ERROR = 1

CONSOLE_LOG_FOLDER = 'console_logs'
XML_FOLDER = 'xml'
REPORT_FOLDER = 'reports'
KEEP_LOG_FOLDER = 'keep_logs'
TEST_SUMMARY_FILENAME = 'test_summary.csv'

REL_PATH_COL = 0
SPECIFIC_TEST_COL = 1
ADDITIONAL_TEST_PARAM_COL = 2
FIRST_TAGS_COL = 3

PASS_VERDICT_STR = 'Verdict: PASS'
FAIL_VERDICT_STR = 'Verdict: FAIL'
ERROR_VERDICT_STR = 'Verdict: ERROR'
ASSERT_VERDICT_STRING = 'ASSERTION FAIL'
NOT_RUN_VERDICT_STR = 'NOT_RUN'
REGEXP_DURATION = re.compile(r'=== \d+ passed(?:, \d+ warnings?)? in (?P<duration>[0-9.]+)(?:s \(.*\)| seconds) ===')

STARTING_TEST_STR = 'Starting Test : '

CODE_MAP = [PASS_VERDICT_STR, FAIL_VERDICT_STR, ERROR_VERDICT_STR, ERROR_VERDICT_STR, ERROR_VERDICT_STR,
            NOT_RUN_VERDICT_STR]

APPROVED_PARAMS = ["BASELINE_TAG", "NEW_RELEASE_TAG"]

# Configurable pattern for external test management IDs/tags (e.g. Jama / Codebeamer / etc.)
TEST_MGMT_TAG_PATTERN = os.environ.get(
    "TEST_MGMT_TAG_PATTERN",
    r'.*(SSYSVRF|SYSINT|TC-FM).*'
)

#################################################
# Nose Command Configuration
#################################################
# Nose options: https://nose.readthedocs.io/en/latest/usage.html
# -dsv: detailed errors,  stdout output printed immediately, verbose
# --with-xunit --xunit-file=<dest_filename> : use xunit plugin, and path to xml file to store the xunit report in.
NOSE_CMD_OPTIONS = ' --tc=include_system_test:true -dsv --with-xunit --xunit-file='

# Rednose options: https://pypi.org/project/rednose/
# --rednose --immediate: use rednose plugin and print test results mid run as well as at the end
REDNOSE_CMD_OPTIONS = ' --rednose --immediate'

#################################################
# Pytest Command Configuration
#################################################
# pytest --cache-clear -vv --keep-duplicates -s --junitxml=$WORKSPACE/results_${Test_Folder}.xml --log-level=DEBUG ${Test_Name}

PYTEST_CMD_OPTIONS = ' -vv -s --show-capture=no --junitxml='

#################################################
# Cypress Command Configuration
#################################################
CYPRESS_CMD_OPTIONS = ' --config-file "local_config.json"' \
                      ' --project "../../../ldx_ui/LDX-Modules/instrument"'
CYPRESS_REPORTER_OPTIONS = ' --reporter mochawesome --reporter-options overwrite=true,html=false,json=true'
CYPRESS_SCRIPT_SPECIFIER_OPTION = ' --spec '
CYPRESS_TAG_SPECIFIER_OPTION = ' --env grepTags='

#################################################
# Behave Command Configuration
#################################################
BEHAVE_CMD_OPTIONS = ''  # placeholder if options required in future
BEHAVE_REPORTER_OPTIONS = ' -f json.pretty -o '
BEHAVE_TAG_SPECIFIER_OPTION = ' --tags='
BEHAVE_REL_PATH = '../../../ldx2_fbl/code/behaveTests'


class CampaignRunnerError(Exception):
    """ Exception class """
    def __init__(self, message, exit_code):
        self.message = message
        self.exit_code = exit_code
        super().__init__(self.message)


class Runner:
    """Class to handle global variables for campaign runner more nicely"""

    def __init__(self):
        self.args = self.parse_cmd_options()
        self.log_subfolder = path.sep.join([self.args.workspace_path, CONSOLE_LOG_FOLDER, self.args.subfolder_name])
        self.xml_subfolder = path.sep.join([self.args.workspace_path, XML_FOLDER, self.args.subfolder_name])
        self.report_subfolder = path.sep.join([self.args.workspace_path, REPORT_FOLDER, self.args.subfolder_name])
        self.log_keep_folder = path.join(self.args.workspace_path, KEEP_LOG_FOLDER)

    @staticmethod
    def parse_cmd_options():
        """ Parse command line """
        parser = argparse.ArgumentParser()
        parser.add_argument("-a", "--append-logs", action="store_true", dest="append_logs", default=False,
                            help="Add new logs and result summary to existing logs folder (default: delete all logs/xml/report folders)")
        parser.add_argument("-b", "--base-path", dest="base_filepath", default='',
                            help="The base filepath where the tests reside (prepended to campaign relative paths)")
        parser.add_argument("-d", "--dry-run", action="store_true", dest="dry_run", default="",
                            help="Perform a dry run (no invocation of test tool)")
        parser.add_argument("-e", "--exclude-tags-pattern", dest="exclude_tags_pattern", default="None",
                            help="Tags to be excluded")
        parser.add_argument("-f", "--campaign-file", dest="campaign_filename", default='campaign.csv',
                            help="Input file defining test script locations vs. tag")
        parser.add_argument("-i", "--include-tags-pattern", dest="include_tags_pattern", default=".*",
                            help="Tags to be included")
        parser.add_argument("-k", "--keep-log-backup", action="store_true", dest="keep_log_backup", default="",
                            help="Backup the last logs folder and result summary to timestamped folder")
        parser.add_argument("-s", "--subfolder", dest="subfolder_name", default="misc",
                            help="The log/xml/report subfolder name (default = misc)")
        parser.add_argument("-t", "--test-tool", dest="test_tool", default="pytest3",
                            help="The test tool to be invoked")
        parser.add_argument("-m", "--match_style", dest="match_style", default="ANY",
                            help="The matching logic for included tags (ANY or ALL)")
        parser.add_argument("-w", "--workspace-path", dest="workspace_path", default=os.getcwd(),
                            help="Path of current workspace (default: current working directory)")
        return parser.parse_args()

    @staticmethod
    def decomment(csvfile):
        """ Remove comments from CSV before parsing """
        for current_row in csvfile:
            # ignore comments and blank rows
            if not current_row.startswith('#') and current_row.replace(',', '').strip():
                yield current_row

    def check_args(self):
        """ Ensure we have minimum needed arguments """
        if not self.args.base_filepath:
            raise CampaignRunnerError("ERROR: Base filepath not provided. Check command options", EXIT_CODE_ERROR)

        print("\nSettings:")
        print("---------")
        print("Base Path:\t\t" + self.args.base_filepath)
        print("Campaign File:\t\t" + self.args.campaign_filename)
        print("Include tag pattern:\t" + self.args.include_tags_pattern)
        print("Exclude tag pattern:\t" + self.args.exclude_tags_pattern)

    @staticmethod
    def get_col_tags(row):
        """ return tags and external test-management tags for a given row """
        tags = []
        external_tags = []

        for column in row[FIRST_TAGS_COL:]:
            if not column:
                continue

            split_tags = [x.strip() for x in column.split(',') if x.strip()]
            tags.extend(split_tags)

            for tag in split_tags:
                if re.match(TEST_MGMT_TAG_PATTERN, tag):
                    external_tags.append(tag)

        return ','.join(tags), ','.join(external_tags)

    def check_for_inclusion(self, include_pattern_list, tags):
        """ is this test included? """
        omit_test = False
        for include_pattern in include_pattern_list:
            omit_test = True
            include_pattern = '.*' + include_pattern + '.*'

            include_match = re.match(include_pattern, tags)
            if include_match:
                omit_test = False
                if self.args.match_style == 'ANY':
                    break  # Any tag match required
            else:
                if self.args.match_style == 'ALL':
                    break  # Must match all tags

        return omit_test

    @staticmethod
    def check_for_exclusion(exclude_pattern_list, tags):
        """ is this test excluded? """
        omit_test = False
        for exclude_pattern in exclude_pattern_list:
            exclude_pattern = '.*' + exclude_pattern + '.*'

            exclude_match = re.match(exclude_pattern, tags)
            if exclude_match:
                omit_test = True
                break

        return omit_test

    def parse_campaign(self):
        """ Parse .csv and add to job list """
        logging.debug("\nProcessing...\n")
        execution_list = []
        with open(self.args.campaign_filename) as csvfile:
            reader = csv.reader(self.decomment(csvfile))
            for row in reader:
                rel_path = row[REL_PATH_COL]
                specific_tc = row[SPECIFIC_TEST_COL]
                additional_test_param = row[ADDITIONAL_TEST_PARAM_COL]

                tags, external_tags = self.get_col_tags(row)

                full_path = os.path.join(self.args.base_filepath, str(rel_path))
                logging.debug("Full Path:\t\t" + str(full_path))
                logging.debug("Specific TC:\t\t" + str(specific_tc))
                logging.debug("Additional Param:\t\t" + str(additional_test_param))
                logging.debug("Tags:\t\t" + tags)
                if external_tags:
                    logging.debug("External test management tag(s):\t\t" + external_tags)

                if not rel_path:
                    raise CampaignRunnerError("\nERROR: relative path not specified. Check campaign file.", EXIT_CODE_ERROR)

                if specific_tc:
                    specific_tc_str = ":" + specific_tc
                else:
                    specific_tc_str = ""

                if self.args.test_tool != 'command':
                    if not path.exists(full_path):
                        print("\nWARNING: file path does not exist for: " + str(full_path) +
                              ". Check base path and campaign file.")

                include_pattern_list = self.args.include_tags_pattern.split(',')
                exclude_pattern_list = self.args.exclude_tags_pattern.split(',')

                omit_test = self.check_for_inclusion(include_pattern_list, tags)
                if not omit_test:
                    omit_test = self.check_for_exclusion(exclude_pattern_list, tags)

                logging.debug("Omit:\t\t" + str(omit_test) + '\n')

                if not omit_test:
                    execution_list.append({
                        'full_path': str(full_path),
                        'current_tc_string': specific_tc_str,
                        'additional_param': additional_test_param,
                        'external_tags': external_tags
                    })

        print("Execution list: " + str(execution_list))
        return execution_list

    def store_nose_result(self, start_line, verdict_line, current_test_file, specific_test, log_filepath,
                          external_tags, hardware='notfound', number='notfound', application='notfound'):
        summary_filepath = path.sep.join([
            self.args.workspace_path,
            CONSOLE_LOG_FOLDER,
            self.args.subfolder_name,
            TEST_SUMMARY_FILENAME
        ])
        with open(summary_filepath, 'a+') as summary_file:
            current_test_pattern = r'.*' + STARTING_TEST_STR + r'(.+)\s+\++.*'
            m = re.match(current_test_pattern, start_line)

            if m:
                current_test = m.group(1)
                print("CURRENT_TEST: " + current_test)

            summary_file.write(current_test_file)

            if specific_test:
                summary_file.write(':' + specific_test.replace(':', '') + ',')
            else:
                summary_file.write(',')

            if PASS_VERDICT_STR in verdict_line:
                summary_file.write('PASS')
            elif FAIL_VERDICT_STR in verdict_line:
                summary_file.write('FAIL')
            elif ERROR_VERDICT_STR in verdict_line:
                summary_file.write('ERROR')
            elif ASSERT_VERDICT_STRING in verdict_line:
                summary_file.write('ASSERT')
            elif NOT_RUN_VERDICT_STR in verdict_line:
                summary_file.write('NOT_RUN')

            summary_file.write(',' + hardware)
            summary_file.write(',' + number)
            summary_file.write(',' + application)

            if verdict_line:
                summary_file.write(',' + log_filepath)
                summary_file.write(',')  # empty report/metadata column for schema consistency
                for tag in external_tags.split(','):
                    if tag:
                        summary_file.write(',' + tag)

                summary_file.write('\n')

    def store_result(self, current_test_file, verdict_string, console_log_filepath, report_filepath, external_tags,
                     hardware='NotFound', number='NotFound', application='NotFound'):
        summary_filepath = path.sep.join([
            self.args.workspace_path,
            CONSOLE_LOG_FOLDER,
            self.args.subfolder_name,
            TEST_SUMMARY_FILENAME
        ])
        with open(summary_filepath, 'a+') as summary_file:
            line = [
                current_test_file,
                verdict_string,
                hardware,
                number,
                application,
                console_log_filepath,
                report_filepath
            ]
            for tag in external_tags.split(','):
                if tag:
                    line.append(tag)

            summary_file.write(','.join(line) + '\n')

    @staticmethod
    def set_cypress_verdict(cypress_exit_code):
        if cypress_exit_code:
            return "FAIL"
        else:
            return "PASS"

    def execute_current_test(self, current_test_file, specific_python_test, additional_param, external_tags_list):
        print("TAGS: " + external_tags_list)
        external_tagstring = ''
        if external_tags_list:
            external_tagstring = external_tags_list.replace(',', '_')

        if self.args.test_tool == 'command':
            console_log_filepath = path.sep.join([self.log_subfolder, external_tagstring + '_console_log.txt'])
            report_filepath = path.sep.join([self.report_subfolder, external_tagstring + '_report.pdf'])
            xml_filepath = None
        else:
            # use external test-management tags only as filename, if available, to keep attachment filenames short
            if external_tagstring:
                console_log_filepath = path.sep.join([self.log_subfolder, external_tagstring + '_log.txt'])
                report_filepath = path.sep.join([self.report_subfolder, external_tagstring + '_report.json'])
                xml_filepath = path.sep.join([self.xml_subfolder, external_tagstring + '.xml'])
            else:
                base_filename = self.get_base_filename(specific_python_test)
                console_log_filepath = path.sep.join([self.log_subfolder, os.path.basename(base_filename).split('.')[0] + '.txt'])
                report_filepath = path.sep.join([self.report_subfolder, os.path.basename(base_filename).split('.')[0] + '.json'])
                xml_filepath = path.sep.join([self.xml_subfolder, os.path.basename(base_filename).split('.')[0] + '.xml'])

        requirements_filepath = self.args.workspace_path

        if self.args.test_tool == 'nose':
            return self.execute_nose_test(console_log_filepath, xml_filepath, specific_python_test, external_tags_list)
        elif self.args.test_tool == 'cypress':
            return self.execute_cypress_test(console_log_filepath, report_filepath, current_test_file, external_tags_list)
        elif self.args.test_tool == 'command':
            return self.execute_shell_test(console_log_filepath, report_filepath, current_test_file,
                                           additional_param, external_tags_list)
        elif self.args.test_tool == 'behave':
            return self.execute_behave_test(console_log_filepath, report_filepath,
                                            os.path.basename(current_test_file), external_tags_list)
        elif self.args.test_tool == 'pytest':
            return self.execute_pytest(console_log_filepath, xml_filepath, current_test_file, external_tags_list,
                                       requirements=path.sep.join([requirements_filepath, "requirements.txt"]))
        elif self.args.test_tool == 'pytest3':
            return self.execute_pytest(console_log_filepath=console_log_filepath,
                                       xml_report_filepath=xml_filepath,
                                       current_test_file=current_test_file,
                                       external_tags_list=external_tags_list,
                                       python_cmd=sys.executable,
                                       requirements=path.sep.join([requirements_filepath, "requirements.txt"]),
                                       additional_param=additional_param)

    def execute_nose_test(self, console_log_filepath, xml_report_filepath, current_test_file, external_tags_list):
        cmd = 'nosetests-2.7' + REDNOSE_CMD_OPTIONS + NOSE_CMD_OPTIONS + xml_report_filepath + ' ' + current_test_file

        print('Executing command: ' + cmd)

        cmd = shlex.split(cmd)
        specific_test_executed = ''
        logging_end = False

        hardware = 'NotFound'
        number = 'NotFound'
        application = 'NotFound'

        with open(console_log_filepath, 'a+') as log:
            process = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
            while process.poll() is None:
                log_line = process.stdout.readline().decode('utf-8', 'replace').replace(u"\uFFFD", "?")
                log.write(log_line)
                sys.stdout.write(log_line)

                if not logging_end:
                    if STARTING_TEST_STR in log_line:
                        actual_test_method_pattern = r'.*' + STARTING_TEST_STR + r'.*\.(.*)\s*\++'
                        actual_test_method_match = re.match(actual_test_method_pattern, log_line)
                        if actual_test_method_match:
                            specific_test_executed = actual_test_method_match.group(1)

                    elif 'Test Run Details:' in log_line:
                        if 'Hardware:' in log_line:
                            p = r'Hardware: (.+)'
                            d = re.findall(p, log_line)
                            hardware = d[0]
                        elif 'Number:' in log_line:
                            p = r"Number: (.+)"
                            d = re.findall(p, log_line)
                            number = d[0]
                        elif 'Application:' in log_line:
                            p = r"Application: (.+)"
                            d = re.findall(p, log_line)
                            application = d[0]

                    elif (PASS_VERDICT_STR in log_line or
                          FAIL_VERDICT_STR in log_line or
                          ERROR_VERDICT_STR in log_line or
                          ASSERT_VERDICT_STRING in log_line):
                        self.store_nose_result("", log_line, current_test_file, specific_test_executed,
                                               console_log_filepath, external_tags_list, hardware, number, application)

                    elif "begin captured logging" in log_line:
                        logging_end = True

            log.flush()

        print("subprocess return code: ", process.returncode)
        return process.returncode

    def execute_cypress_test(self, console_log_filepath, json_report_filepath, current_test_file, external_tags_list):
        run_tags_list = external_tags_list.replace(',', ' ')

        with open(console_log_filepath, 'a+', encoding='utf-8') as log:
            cmd = r'npx cypress run ' + CYPRESS_CMD_OPTIONS + CYPRESS_REPORTER_OPTIONS + ',reportFilename=' + \
                  json_report_filepath + CYPRESS_SCRIPT_SPECIFIER_OPTION + '\"' + current_test_file + '\"' + \
                  CYPRESS_TAG_SPECIFIER_OPTION + '\"' + run_tags_list + '\"'

            print('Executing command: \n' + cmd)

            cmd = shlex.split(cmd)
            process = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
            output = process.communicate()[0]
            returncode = process.returncode

            log.write(output.decode('utf-8'))
            print(output.decode("utf-8"))
            log.flush()
            verdict_string = self.set_cypress_verdict(returncode)
            self.store_result(current_test_file, verdict_string, console_log_filepath,
                              json_report_filepath, external_tags_list)

        print("subprocess return code: ", returncode)
        return returncode

    def execute_shell_test(self, console_log_filepath, pdf_report_filepath, current_test_file, additional_param, external_tags_list):
        with open(console_log_filepath, 'a+', encoding='utf-8') as log:
            cmd = os.path.abspath(current_test_file)
            print('Executing command: \n' + cmd)

            ret = subprocess.run(cmd, capture_output=True, shell=True, cwd=os.path.dirname(current_test_file))
            output = ret.stdout
            returncode = ret.returncode

            print(output.decode("utf-8"))
            log.write(output.decode('utf-8'))
            log.flush()

            verdict_string = self.set_cypress_verdict(returncode)
            print('Verdict String: ' + verdict_string)

            cmd = 'cp ' + additional_param + ' ' + pdf_report_filepath
            print('Copy report file command: \n' + cmd)

            ret = subprocess.run(cmd, capture_output=True, shell=True)
            output = ret.stdout
            returncode = ret.returncode

            print(output.decode("utf-8"))
            log.write(output.decode('utf-8'))
            log.flush()

            self.store_result(current_test_file, verdict_string, console_log_filepath,
                              pdf_report_filepath, external_tags_list)

        print("subprocess return code: ", returncode)
        return returncode

    def execute_behave_test(self, console_log_filepath, json_report_filepath, current_test_file, external_tags_list):
        run_tags_list = external_tags_list.replace(',', ' ')

        with open(console_log_filepath, 'a+', encoding='utf-8') as log:
            print("Current test file: " + current_test_file)

            report_filename = current_test_file.split('.')[0] + ".json"

            cmd = 'docker exec lumira-fbldev bash -c ' + '\"' + \
                  'export FBL_BUILD_DIR=/reporoot/build-behave; cd code/behaveTests/features; behave ' + \
                  BEHAVE_CMD_OPTIONS + BEHAVE_REPORTER_OPTIONS + '\"' + report_filename + '\"' + \
                  BEHAVE_TAG_SPECIFIER_OPTION + '\"' + run_tags_list + '\" ' + current_test_file + '\"'
            print('Executing command: \n' + cmd)

            ret = subprocess.run(cmd, capture_output=True, shell=True)
            output = ret.stdout
            returncode = ret.returncode

            log.write(output.decode('utf-8'))
            print(output.decode("utf-8"))
            log.flush()

            cmd = 'docker exec lumira-fbldev bash -c ' + '\"' + \
                  'cat /reporoot/code/behaveTests/features/' + report_filename + '\"' + '> ' + json_report_filepath
            print('Executing report copy command: \n' + cmd)

            subprocess.run(cmd, capture_output=True, shell=True)

            verdict_string = self.set_cypress_verdict(returncode)
            self.store_result(current_test_file, verdict_string, console_log_filepath,
                              json_report_filepath, external_tags_list)

        print("subprocess return code: ", returncode)
        return returncode

    def get_base_filename(self, current_test_path):
        truncated_path = current_test_path.replace(self.args.base_filepath, '')

        if truncated_path[0] == '/':
            truncated_path = truncated_path.lstrip('/')

        base_filename = re.sub(r'\.py$|\./', '', truncated_path)
        base_filename = re.sub(r'\.cy$|\./', '', base_filename)
        base_filename = re.sub(r'\.feature$|\./', '', base_filename)
        base_filename = re.sub(r'[./:]', '-', base_filename)

        return base_filename

    @staticmethod
    def create_output_folders(folders):
        for out_dir in folders:
            if os.path.isdir(out_dir):
                try:
                    shutil.rmtree(out_dir)
                except OSError:
                    raise CampaignRunnerError("ERROR: cannot remove existing subfolder " + out_dir, EXIT_CODE_ERROR)
            try:
                os.makedirs(out_dir)
            except OSError:
                raise CampaignRunnerError("ERROR: cannot create subfolder " + out_dir, EXIT_CODE_ERROR)

    def set_dummy_result(self):
        if self.args.test_tool == 'nose':
            self.store_nose_result("", "NOT_RUN", "", "", "", "")
        else:
            self.store_result("", "NOT_RUN", "", "", "")

    def execute_tests(self, execution_list):
        print("\nTests to be run:")
        print("================")
        for test in execution_list:
            sys.stdout.write(test['full_path'])
            if test['current_tc_string']:
                sys.stdout.write(test['current_tc_string'])
            sys.stdout.write('\n')
        sys.stdout.write('\n')

        if not self.args.dry_run:
            self.create_output_folders([self.log_subfolder, self.xml_subfolder, self.report_subfolder])

            fail_count = 0

            # Create a dummy result if nothing executed (to satisfy external test manager tool)
            if not execution_list:
                self.set_dummy_result()
            else:
                for current_test in execution_list:
                    external_tags_list = current_test['external_tags']
                    current_test_file = current_test['full_path']
                    selected_specific_test = current_test['current_tc_string']
                    additional_param = current_test['additional_param']
                    current_specific_nose_test = current_test_file + selected_specific_test

                    fail_flag = self.execute_current_test(current_test_file, current_specific_nose_test,
                                                          additional_param, external_tags_list)

                    if fail_flag:
                        fail_count += 1

            if not execution_list:
                raise CampaignRunnerError("INFO: Exiting... Empty execution list", EXIT_CODE_ERROR)
            elif fail_count:
                raise CampaignRunnerError("INFO: Exiting... FAILURES: {:d}".format(fail_count), EXIT_CODE_ERROR)
            else:
                raise CampaignRunnerError("INFO: Exiting... ALL PASS", EXIT_CODE_OK)

    def clean_output_files(self):
        try:
            for folder in [CONSOLE_LOG_FOLDER, XML_FOLDER]:
                filepath = os.path.join(self.args.workspace_path, folder)

                if os.path.exists(filepath):
                    shutil.rmtree(filepath)

        except OSError as err:
            raise CampaignRunnerError("ERROR: failed to clean output files. " + str(err), EXIT_CODE_ERROR)

    def backup_logs(self):
        timestamp_str = datetime.today().strftime('%y%m%d_%H%M%S')
        new_folder_str = os.path.join(self.log_keep_folder, timestamp_str)

        if os.path.exists(self.log_subfolder) and os.path.isdir(self.log_subfolder):
            try:
                shutil.move(self.log_subfolder, new_folder_str)
            except OSError as err:
                raise CampaignRunnerError("ERROR: failed to backup logs. " + str(err), EXIT_CODE_ERROR)

    # def execute_pytest(self, console_log_filepath, xml_report_filepath, current_test_file, external_tags_list,
    #                    python_cmd="python2.7",
    #                    requirements="system_tools/jama_utils/requirements27.txt",
    #                    additional_param=""):
    def execute_pytest(self, console_log_filepath, xml_report_filepath, current_test_file,
                       external_tags_list,
                       python_cmd=sys.executable,
                       requirements="system_tools/jama_utils/requirements27.txt",
                       additional_param=""):
        # pip_cmd = f"{python_cmd} -m pip install -r {requirements}"
        # os.system(pip_cmd)
        subprocess.run(
                [python_cmd, "-m", "pip", "install", "-r", requirements],
                check=False
)

        cmd = f"{python_cmd} -m pytest {PYTEST_CMD_OPTIONS}{xml_report_filepath} {current_test_file}"

        print(f'Executing command: {cmd}')

        # cmd = shlex.split(cmd)
        # specific_test_executed = ''
        # logging_end = False

        cmd = [
        python_cmd,
    "-m",
    "pytest",
    "-vv",
    "-s",
    "--show-capture=no",
    "--junitxml=" + xml_report_filepath,
    current_test_file
]

        hardware = 'NotFound'
        number = 'NotFound'
        application = 'NotFound'
        duration = 'NotFound'
        rig = os.environ.get('NODE_NAME', 'unknown_rig')

        specific_test_executed = ''
        logging_end = False

        param_list = [x.split(':') for x in additional_param.split(';')]
        for x in param_list:
            if len(x) == 2:
                envvar = x[0]
                envval = x[1]
                if envvar in APPROVED_PARAMS:
                    os.environ[envvar] = envval
                else:
                    print(f"*** Unapproved additional parameter: {envvar}:{envval}")

        with open(console_log_filepath, 'a+') as log:
            process = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
            while process.poll() is None:
                log_line = process.stdout.readline().decode('utf-8', 'replace').replace(u"\uFFFD", "?")
                log.write(log_line)
                sys.stdout.write(log_line)

                if not logging_end:
                    if STARTING_TEST_STR in log_line:
                        actual_test_method_pattern = r'.*' + STARTING_TEST_STR + r'.*\.(.*)\s*\++'
                        actual_test_method_match = re.match(actual_test_method_pattern, log_line)
                        if actual_test_method_match:
                            specific_test_executed = actual_test_method_match.group(1)

                    elif 'Test Run Details:' in log_line:
                        if 'Hardware:' in log_line:
                            p = r'Hardware: (.+)'
                            d = re.findall(p, log_line)
                            hardware = d[0]
                        elif 'Number:' in log_line:
                            p = r"Number: (.+)"
                            d = re.findall(p, log_line)
                            number = d[0]
                        elif 'Application:' in log_line:
                            p = r"Application: (.+)"
                            d = re.findall(p, log_line)
                            application = d[0]
                    elif REGEXP_DURATION.search(log_line):
                        duration = float(REGEXP_DURATION.search(log_line).group(1))
                    elif ASSERT_VERDICT_STRING in log_line:
                        self.store_pytest_result(log_line, current_test_file, specific_test_executed,
                                                 console_log_filepath, external_tags_list,
                                                 hardware, number, application)
                        log.flush()
                        return 1

                    elif "begin captured logging" in log_line:
                        logging_end = True

            log.flush()

        print("subprocess return code: ", process.returncode)
        try:
            verdict = CODE_MAP[process.returncode]
        except IndexError:
            verdict = NOT_RUN_VERDICT_STR

        self.store_pytest_result(verdict, current_test_file, specific_test_executed,
                                 console_log_filepath, external_tags_list,
                                 hardware, number, application, duration, rig)

        return process.returncode

    def store_pytest_result(self, verdict_line, current_test_file, specific_test, log_filepath, external_tags,
                            hardware='notfound', number='notfound', application='notfound',
                            duration='notfound', rig='notfound'):
        summary_filepath = path.sep.join([
            self.args.workspace_path,
            CONSOLE_LOG_FOLDER,
            self.args.subfolder_name,
            TEST_SUMMARY_FILENAME
        ])
        with open(summary_filepath, 'a+') as summary_file:
            verdict = None
            if PASS_VERDICT_STR in verdict_line:
                verdict = 'PASS'
            elif FAIL_VERDICT_STR in verdict_line:
                verdict = 'FAIL'
            elif ERROR_VERDICT_STR in verdict_line:
                verdict = 'ERROR'
            elif ASSERT_VERDICT_STRING in verdict_line:
                verdict = 'ASSERT'
            elif NOT_RUN_VERDICT_STR in verdict_line:
                verdict = 'NOT_RUN'

            if verdict:
                line = [
                    current_test_file,
                    verdict,
                    hardware,
                    number,
                    application,
                    log_filepath,
                    f"Duration: {duration} Rig: {rig}"
                ]
                for tag in external_tags.split(','):
                    if tag:
                        line.append(tag)
                summary_file.write(','.join(line) + '\n')

    def main(self):
        """ Top level function to start processing """
        logging.basicConfig(level=logging.DEBUG, filename='campaign_runner.log')
        try:
            self.check_args()

            if self.args.keep_log_backup:
                self.backup_logs()

            if not self.args.append_logs:
                self.clean_output_files()

            test_list = self.parse_campaign()
            self.execute_tests(test_list)

        except CampaignRunnerError as e:
            print(e.message)
            return e.exit_code

        return EXIT_CODE_OK


if __name__ == "__main__":
    runner = Runner()
    exit(runner.main())
