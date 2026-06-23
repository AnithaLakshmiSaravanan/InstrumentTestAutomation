import argparse
import csv
import json
import os
import sys
import subprocess
import keyring

# Add workspace to path before importing campaign modules
_workspace = os.environ.get("WORKSPACE") or os.environ.get("GITHUB_WORKSPACE") or os.getcwd()
if _workspace not in sys.path:
    sys.path.insert(0, _workspace)

from campaign.jama_utils.cb_rest import Codebeamer, CodebeamerError

SERVICE = "codebeamer"

SUMMARY_FILE_VERDICT_COL_INDEX = 1
SUMMARY_FILE_HARDWARE_COL_INDEX = 2
SUMMARY_FILE_SERIAL_COL_INDEX = 3
SUMMARY_FILE_SOFTWARE_COL_INDEX = 4
SUMMARY_FILE_LOGPATH_COL_INDEX = 5
SUMMARY_FILE_REPORT_COL_INDEX = 6
SUMMARY_FILE_FIRST_TAG_COL_INDEX = 7

OUTPUT_TEST_CANDIDATES_FILENAME = "test_list.json"

WORKSPACE_PATH = os.environ.get("WORKSPACE") or os.environ.get("GITHUB_WORKSPACE") or os.getcwd()
CAMPAIGN_RUNNER_SUBDIR = os.environ.get("CAMPATH", "campaign/jama_utils")
CAMPAIGN_RUNNER_PATH = os.path.join(WORKSPACE_PATH, CAMPAIGN_RUNNER_SUBDIR)

CAMPAIGN_FILENAME = "campaign/campaign.csv"
INPUT_TEST_SUMMARY_FILENAME = "test_summary.csv"
INPUT_TEST_SUMMARY_FILEPATH = os.path.join(WORKSPACE_PATH, "console_logs/jama", INPUT_TEST_SUMMARY_FILENAME)

FIRST_TAGS_COL = 3
CODEBEAMER_ID_COLUMN_INDEX = 9
campaign_runner_full_filepath = os.path.join(WORKSPACE_PATH, CAMPAIGN_FILENAME)
campaign_runner_full_filepath = os.environ.get("CSV_OVERWRITE", campaign_runner_full_filepath)

csv_tags_map = {}
rigs = {}
args = None


def setup_rigs():
    rigs["USBMUX"] = os.environ.get("USB_RIGS", "").split()
    rigs["FULL"] = os.environ.get("FULL_RIGS", "").split()
    rigs["ULTRA"] = os.environ.get("ULTRA_RIGS", "").split()
    rigs["DEBUG"] = os.environ.get("DEBUG_RIGS", "").split()


def create_missing_attachment_web_link():
    return "<h2><span style=\"color: #ff0000;\">No log available: Check automated test exists and ran OK</span></h2>"


def parse_campaign():
    with open(campaign_runner_full_filepath, newline="") as csvfile:
        reader = csv.reader(csvfile)
        for row in reader:
            if not row or row[0].startswith("#"):
                continue

            tc_ids = row[CODEBEAMER_ID_COLUMN_INDEX:]
            tags = [x for x in row[FIRST_TAGS_COL:CODEBEAMER_ID_COLUMN_INDEX] if x]

            for tc_id in tc_ids:
                if tc_id:
                    csv_tags_map[tc_id] = tags


def set_workspace_vars():
    workspace = os.environ.get("WORKSPACE") or os.environ.get("GITHUB_WORKSPACE") or os.getcwd()
    os.environ["PYTHONPATH"] = workspace


def parse_cmd_options():
    global args
    parser = argparse.ArgumentParser()

    parser.add_argument("-f", "--test-tool", dest="test_tool", default="pytest3",
                        help="Test tool to be executed (passed through)")
    parser.add_argument("-b", "--base-path", dest="base_filepath", default="",
                        help="The base filepath where the tests reside")
    parser.add_argument("-p", "--project", dest="project", default=os.environ.get("CODEBEAMER_PROJECT_NAME"),
                        help="Codebeamer project name")
    parser.add_argument("-t", "--tracker", dest="tracker", default=os.environ.get("CODEBEAMER_TEST_RUN_TRACKER"),
                        help="Codebeamer test run tracker name or ID")
    parser.add_argument("-u", "--user", dest="username", default=os.environ.get("CODEBEAMER_USERNAME"),
                        help="Codebeamer username")
    parser.add_argument("-k", "--password", dest="password", default=os.environ.get("CODEBEAMER_PASSWORD"),
                        help="Codebeamer password")
    parser.add_argument("-s", "--skip-passed", action="store_true", dest="skip_passed", default=False,
                        help="Skip test runs that are already passed")
    parser.add_argument("-v", "--verbose", action="store_true", dest="verbose", default=False,
                        help="Enable verbose debug")
    parser.add_argument("-l", "--list", action="store_true", dest="list", default=False,
                        help="Just save the json list of tests")
    parser.add_argument("-r", "--test-run", dest="test_run", type=int,
                        help="Run a single Codebeamer test run item ID")
    parser.add_argument("--base-url", dest="base_url", default=os.environ.get("CODEBEAMER_BASE_URL"),
                        help="Codebeamer base URL")
    parser.add_argument("--matrix-github", action="store_true", dest="matrix_github", default=False,
                        help="Output the test list in GitHub Actions matrix format")

    args = parser.parse_args()

    if not args.base_url:
        parser.error("Base URL is required; set --base-url or CODEBEAMER_BASE_URL")
    if not args.username:
        parser.error("Username is required; set --user or CODEBEAMER_USERNAME")


def verbose_print(msg):
    if args.verbose:
        print(msg)


def debug_print(msg):
    if getattr(args, "matrix_github", False):
        print(msg, file=sys.stderr)
    else:
        print(msg)


class CodebeamerCampaign:
    def __init__(self):
        try:
            password = args.password or keyring.get_password(SERVICE, args.username)
            if not password:
                password = input("Please enter Codebeamer password: ")
                keyring.set_password(SERVICE, args.username, password)

            self.cb = Codebeamer(args.base_url, args.username, password, debug=args.verbose)
            self.project_id = self.cb.get_project_id(args.project)

            if args.tracker and str(args.tracker).isdigit():
                self.tracker_id = int(args.tracker)
            else:
                self.tracker_id = self.cb.get_manual_test_run_tracker(self.project_id)

        except Exception as e:
            debug_print(f"Error initializing Codebeamer API: {e}")
            sys.exit(1)

        self.runs = []

    def get_verdict_and_log_name(self, tc_name_str):
        overriding_failure = False
        verdict = "FAIL"
        logpath = ""
        report_path = ""

        hardware = "NotFound"
        software = "NotFound"
        serial = "NotFound"

        with open(INPUT_TEST_SUMMARY_FILEPATH, newline="") as summary_file:
            reader = csv.reader(summary_file)
            for cols in reader:
                if not cols:
                    continue

                verbose_print("Summary line: " + ",".join(cols))
                num_cols = len(cols)

                if num_cols >= SUMMARY_FILE_FIRST_TAG_COL_INDEX:
                    for index in range(SUMMARY_FILE_FIRST_TAG_COL_INDEX, num_cols):
                        current_verdict = cols[SUMMARY_FILE_VERDICT_COL_INDEX]

                        if tc_name_str in cols[index]:
                            if current_verdict != "PASS":
                                overriding_failure = True

                            verdict = current_verdict
                            hardware = cols[SUMMARY_FILE_HARDWARE_COL_INDEX]
                            serial = cols[SUMMARY_FILE_SERIAL_COL_INDEX]
                            software = cols[SUMMARY_FILE_SOFTWARE_COL_INDEX]
                            logpath = cols[SUMMARY_FILE_LOGPATH_COL_INDEX]

                            if len(cols) > SUMMARY_FILE_REPORT_COL_INDEX:
                                report_path = cols[SUMMARY_FILE_REPORT_COL_INDEX]

        if overriding_failure:
            verdict = "FAIL"

        if verdict == "PASS":
            cb_verdict = "PASSED"
        elif verdict == "NOT_RUN":
            cb_verdict = "NOT_RUN"
        else:
            cb_verdict = "FAILED"

        return {
            "verdict": cb_verdict,
            "log": logpath,
            "report": report_path,
            "hardware": hardware,
            "software": software,
            "serial_no": serial
        }

    def gather_test_run_info(self):
        self.runs = self.cb.get_all_test_runs(self.tracker_id)

    def get_test_case_key_from_run(self, run_id):
        return self.cb.get_test_case_id(run_id)

    def get_test_status_from_run(self, run_id):
        return self.cb.get_result_status(run_id)

    def campaign_has_test_case_id(self, testcase_id):
        if not testcase_id:
            return False

        testcase_id = str(testcase_id)
        with open(campaign_runner_full_filepath, newline="") as csvfile:
            reader = csv.reader(csvfile)
            for row in reader:
                if not row or row[0].startswith("#"):
                    continue

                if testcase_id in [value.strip() for value in row[CODEBEAMER_ID_COLUMN_INDEX:] if value.strip()]:
                    return True

        return False

    def fetch_tests(self, join_labels=False, write_to_file=False):
        self.gather_test_run_info()
        tc_candidate_lst = []
        debug_print("\n\nFetching tests to be run...")

        for run in self.runs:
            run_id = run["id"]
            tc_id = self.get_test_case_key_from_run(run_id)
            tc_tags = csv_tags_map.get(str(tc_id), [])
            debug_print(f"TC ID to lookup tags: {tc_id} Tags: {tc_tags}")

            if "USBMUX" in tc_tags:
                labels = rigs["USBMUX"]
            elif "ULTRA" in tc_tags:
                labels = rigs["ULTRA"]
            elif "DEBUG" in tc_tags:
                labels = rigs["DEBUG"]
            else:
                labels = rigs["FULL"]

            if join_labels:
                label_value = " || ".join(labels)
            else:
                label_value = labels[0] if len(labels) == 1 else labels

            testcase_info = {
                "tc_project_id": str(tc_id),
                "tr_api_id": run_id,
                "tr_project_id": run.get("name", str(run_id)),
                "label": label_value
            }

            status = self.get_test_status_from_run(run_id)
            if args.skip_passed and str(status).lower() == "passed":
                debug_print(f"Skipping: {run_id}")
            else:
                debug_print(testcase_info)
                tc_candidate_lst.append(testcase_info)

        if write_to_file:
            debug_print("\nWriting candidates to file: " + OUTPUT_TEST_CANDIDATES_FILENAME)
            with open(OUTPUT_TEST_CANDIDATES_FILENAME, "w+") as candidate_file:
                json.dump(tc_candidate_lst, candidate_file)

        return tc_candidate_lst

    def build_attachment_candidates(self, result):
        attachments = []

        if result.get("log"):
            attachments.append({
                "path": result["log"],
                "description": "Automation console log",
                "label": "Console Log"
            })

        if result.get("report"):
            attachments.append({
                "path": result["report"],
                "description": "Automation execution report",
                "label": "Execution Report"
            })

        return attachments

    def upload_result_attachments(self, test_run_id, result):
        attachments = self.build_attachment_candidates(result)
        uploaded = self.cb.upload_attachments(test_run_id, attachments)

        links = []
        for item in uploaded:
            if item.get("id"):
                links.append(self.cb.create_attachment_link(item["id"], item["label"]))
            elif item.get("path"):
                links.append(f"{item['label']}: {item['path']}")

        return links

    def build_actual_result_text(self, result, attachment_links=None):
        lines = []

        if attachment_links:
            lines.append("Attachments:")
            lines.extend(attachment_links)
        elif result.get("log") or result.get("report"):
            lines.append("Attachments:")
            if result.get("log"):
                lines.append(f"Log: {result['log']}")
            if result.get("report"):
                lines.append(f"Report: {result['report']}")
        else:
            lines.append(create_missing_attachment_web_link())

        lines.append(f"HW: {result['hardware']}")
        lines.append(f"SW: {result['software']}")
        lines.append(f"SN: {result['serial_no']}")

        return "\n".join(lines)

    def build_structured_field_values(self, result, actual_result):
        return {
            "Instrument HW": result["hardware"],
            "Actual Text": actual_result,
            "Instrument SW Build:": result["software"],
            "Meter SN": result["serial_no"],
            "Instrument HW version": result["hardware"]
        }

    def commit_test(self, result, test_run_id, steps):
        print("\nCommitting result to Codebeamer...")

        attachment_links = self.upload_result_attachments(test_run_id, result)
        actual_result = self.build_actual_result_text(result, attachment_links)
        field_values = self.build_structured_field_values(result, actual_result)

        self.cb.checkin_runsteps(
            test_run_id=test_run_id,
            steps=steps,
            result=result["verdict"],
            actual_result=actual_result,
            extra_field_values=field_values,
            conclusion="Execution completed successfully" if result["verdict"] == "PASSED" else "Execution completed with failures"
        )

        print("\n...Test committed")

    def execute_test(self, test_run):
        testcase_id = self.cb.get_test_case_id(test_run)
        print(f"\nRunning test {testcase_id} ({test_run}) using campaign runner...")

        tc_status = self.cb.get_result_status(test_run)
        if args.skip_passed and str(tc_status).lower() == "passed":
            print("*** Skipping: " + str(testcase_id))
            exit(2)

        steps = self.cb.checkout_runsteps(test_run)

        try:
            base_path = args.base_filepath if args.base_filepath != "" else WORKSPACE_PATH
            print("BASE TEST PATH:" + base_path)

            tags = self.cb.get_test_case_tags(testcase_id)
            if self.campaign_has_test_case_id(testcase_id):
                include_pattern = str(testcase_id)
                print(f"Using Codebeamer test case ID as include pattern: {include_pattern}")
            elif tags:
                include_pattern = "|".join(tags)
                print(f"Test case {testcase_id} has tags: {tags}")
                print(f"Include pattern: {include_pattern}")
            else:
                # Fallback to numeric ID if no tags found
                include_pattern = str(testcase_id)
                print(f"No tags found for test case {testcase_id}, using numeric ID as fallback")

            campaign_runner_options = [
                "-s", "jama",
                "-t", args.test_tool,
                "-b", base_path,
                "-f", campaign_runner_full_filepath,
                "-i", include_pattern,
                "-w", WORKSPACE_PATH
            ]

            cmd = [sys.executable, "-u", os.path.join(CAMPAIGN_RUNNER_PATH, "campaign_runner.py")]
            cmd.extend(campaign_runner_options)

            print(" ".join(cmd))
            completed = subprocess.run(cmd, check=False)

            result = self.get_verdict_and_log_name(str(testcase_id))
            self.commit_test(result, test_run, steps)

            if completed.returncode != 0 or result["verdict"] != "PASSED":
                exit(1)

        except Exception:
            try:
                self.cb.unlock_test_run(test_run)
            except Exception as unlock_err:
                debug_print(f"Warning: failed to unlock test run {test_run}: {unlock_err}")
            raise

    def main(self):
        if args.matrix_github:
            parse_campaign()
            test_list = self.fetch_tests(write_to_file=False)
            matrix_obj = {"include": test_list}
            debug_print(f"GitHub Actions matrix output:\n{json.dumps(matrix_obj)}")
            print(f"test_matrix={json.dumps(matrix_obj)}")
        elif args.list:
            parse_campaign()
            self.fetch_tests(join_labels=True, write_to_file=True)
        else:
            set_workspace_vars()
            self.execute_test(args.test_run)


def main():
    parse_cmd_options()
    setup_rigs()

    campaign = CodebeamerCampaign()
    campaign.main()


if __name__ == "__main__":
    main()
