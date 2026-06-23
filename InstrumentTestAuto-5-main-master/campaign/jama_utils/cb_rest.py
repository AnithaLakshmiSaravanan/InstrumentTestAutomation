import os
import time
import copy
import requests
from requests.auth import HTTPBasicAuth


class CodebeamerError(Exception):
    """Base exception for Codebeamer API errors."""


class Codebeamer:

    def __init__(self, base_url, username, password, debug=False, retry_delay=2, timeout=30):
        if not base_url:
            raise CodebeamerError("Codebeamer base URL is required. Set --base-url or CODEBEAMER_BASE_URL.")
        self.base_url = base_url.rstrip("/")
        self.debug = debug
        self.retry_delay = retry_delay
        self.timeout = timeout

        self.session = requests.Session()
        self.session.auth = HTTPBasicAuth(username, password)
        self.session.headers.update({
            "Accept": "application/json",
            "Content-Type": "application/json"
        })
        # Configure SSL verification behavior from environment variables.
        # Prefer an explicit CA bundle path, else allow disabling verification.
        ca_bundle = os.environ.get("CODEBEAMER_CA_BUNDLE") or os.environ.get("REQUESTS_CA_BUNDLE")
        if ca_bundle:
            # If provided, and points to a file, use it as the CA bundle path.
            if os.path.isfile(ca_bundle):
                self.session.verify = ca_bundle
                self._log(f"Using CA bundle for SSL verification: {ca_bundle}")
            else:
                # If the value is not a file path, leave requests default (True)
                self._log(f"CODEBEAMER_CA_BUNDLE set but file not found: {ca_bundle}")

        else:
            insecure = os.environ.get("CODEBEAMER_INSECURE", "").lower()
            if insecure in ("1", "true", "yes"):
                self.session.verify = False
                self._log("SSL verification disabled via CODEBEAMER_INSECURE")

    # --------------------------------------------------
    # CORE REQUEST HELPERS
    # --------------------------------------------------

    def _log(self, msg):
        if self.debug:
            print(msg)

    def ask(self, resource, method="GET", json=None, params=None, files=None, headers=None, retry=True):
        if resource.startswith("/"):
            resource = resource[1:]

        url = f"{self.base_url}/{resource}"
        self._log(f"{method} {url}")

        request_headers = dict(self.session.headers)
        if headers:
            request_headers.update(headers)

        if files and request_headers.get("Content-Type") == "application/json":
            request_headers.pop("Content-Type", None)

        try:
            response = self.session.request(
                method=method,
                url=url,
                json=json,
                params=params,
                files=files,
                headers=request_headers,
                timeout=self.timeout
            )
        except requests.exceptions.ConnectionError as e:
            if retry:
                self._log("Retrying Codebeamer request after connection error")
                time.sleep(self.retry_delay)
                response = self.session.request(
                    method=method,
                    url=url,
                    json=json,
                    params=params,
                    files=files,
                    headers=request_headers,
                    timeout=self.timeout
                )
            else:
                raise CodebeamerError(f"Connection error for {url}: {e}") from e

        if response.status_code in (429, 500, 502, 503, 504) and retry:
            self._log(f"Retrying Codebeamer request due to status {response.status_code}")
            time.sleep(self.retry_delay)
            response = self.session.request(
                method=method,
                url=url,
                json=json,
                params=params,
                files=files,
                headers=request_headers,
                timeout=self.timeout
            )

        if response.status_code >= 300:
            raise CodebeamerError(
                f"Codebeamer API non-success code {response.status_code} for {url}: {response.text}"
            )

        return response

    def ask_json(self, resource, method="GET", json=None, params=None, files=None, headers=None, retry=True):
        response = self.ask(
            resource=resource,
            method=method,
            json=json,
            params=params,
            files=files,
            headers=headers,
            retry=retry
        )
        if not response.content:
            return None
        return response.json()

    def ask_big(self, resource, item_key="itemRefs", page_size=100, params=None):
        if params is None:
            params = {}

        page = 1
        data = []

        while True:
            current_params = dict(params)
            current_params["page"] = page
            current_params["pageSize"] = page_size

            resp = self.ask_json(resource, params=current_params) or {}
            page_items = resp.get(item_key, [])

            if not page_items:
                break

            data.extend(page_items)

            total = resp.get("total")
            if total is not None and len(data) >= total:
                break

            if len(page_items) < page_size:
                break

            page += 1

        return data

    # --------------------------------------------------
    # FIELD HELPERS
    # --------------------------------------------------

    def _field_sections(self, fields_payload):
        if isinstance(fields_payload, list):
            return {
                "editableFields": [],
                "readOnlyFields": fields_payload,
                "readOnlyTableFields": [],
                "editableTableFields": []
            }

        return {
            "editableFields": fields_payload.get("editableFields", []) if fields_payload else [],
            "readOnlyFields": fields_payload.get("readOnlyFields", []) if fields_payload else [],
            "readOnlyTableFields": fields_payload.get("readOnlyTableFields", []) if fields_payload else [],
            "editableTableFields": fields_payload.get("editableTableFields", []) if fields_payload else []
        }

    def _all_non_table_fields(self, fields_payload):
        sections = self._field_sections(fields_payload)
        return sections["editableFields"] + sections["readOnlyFields"]

    def _all_table_fields(self, fields_payload):
        sections = self._field_sections(fields_payload)
        return sections["readOnlyTableFields"] + sections.get("editableTableFields", [])

    def _get_field_by_name(self, fields_payload, name):
        lname = name.lower()

        for field in self._all_non_table_fields(fields_payload):
            if field.get("name", "").lower() == lname:
                return field

        for field in self._all_table_fields(fields_payload):
            if field.get("name", "").lower() == lname:
                return field

        return None

    def _extract_choice_name(self, field):
        if not field:
            return None

        values = field.get("values", [])
        if values and isinstance(values, list):
            first = values[0]
            if isinstance(first, dict):
                return first.get("name")

        return field.get("value")

    def _extract_table_first_reference(self, table_field):
        if not table_field:
            return None

        rows = table_field.get("values", [])
        try:
            first_row = rows[0]
            first_cell = first_row[0]
            cell_values = first_cell.get("values", [])
            if cell_values and isinstance(cell_values[0], dict):
                return cell_values[0]
        except (IndexError, KeyError, TypeError):
            return None

        return None

    # --------------------------------------------------
    # PROJECTS
    # --------------------------------------------------

    def get_projects(self):
        return self.ask_json("/cb/api/v3/projects")

    def get_project_id(self, project_name):
        projects = self.get_projects()

        for project in projects:
            if project.get("name") == project_name:
                return project["id"]

        raise CodebeamerError(f"Project '{project_name}' not found")

    # --------------------------------------------------
    # TRACKERS
    # --------------------------------------------------

    def get_trackers(self, project_id):
        return self.ask_json(f"/cb/api/v3/projects/{project_id}/trackers")

    def get_manual_test_run_tracker(self, project_id):
        trackers = self.get_trackers(project_id)

        for tracker in trackers:
            name = tracker.get("name", "").lower()
            if "manual test run" in name:
                return tracker["id"]

        raise CodebeamerError("Manual Test Run tracker not found")

    # --------------------------------------------------
    # TEST RUNS
    # --------------------------------------------------

    def get_test_runs(self, tracker_id, page=1, page_size=100):
        return self.ask_json(
            f"/cb/api/v3/trackers/{tracker_id}/items",
            params={"page": page, "pageSize": page_size}
        )

    def get_all_test_runs(self, tracker_id, page_size=100):
        return self.ask_big(
            f"/cb/api/v3/trackers/{tracker_id}/items",
            item_key="itemRefs",
            page_size=page_size
        )

    def get_test_run_ids(self, tracker_id):
        return [item["id"] for item in self.get_all_test_runs(tracker_id)]

    def get_test_run(self, test_run_id):
        return self.ask_json(f"/cb/api/v3/items/{test_run_id}")

    def get_testrun_and_case(self, test_run_id):
        run = self.get_test_run(test_run_id)
        fields = self.get_test_run_fields(test_run_id)
        run["fields"] = fields
        run["testCaseReference"] = self.get_test_case(test_run_id)
        return run

    # --------------------------------------------------
    # LOCK / UNLOCK TEST RUN
    # --------------------------------------------------

    def testrun_islocked(self, test_run_id):
        resp = self.ask_json(f"/cb/api/v3/items/{test_run_id}/lock") or {}
        return resp.get("locked", False)

    def lock_test_run(self, test_run_id, duration="1:30h", hard=True):
        # For hard locks the Codebeamer API expects no 'duration' field.
        if hard:
            payload = {"hard": True}
        else:
            payload = {"duration": duration, "hard": False}
        return self.ask_json(
            f"/cb/api/v3/items/{test_run_id}/lock",
            method="PUT",
            json=payload
        )

    def unlock_test_run(self, test_run_id):
        return self.ask_json(
            f"/cb/api/v3/items/{test_run_id}/lock",
            method="DELETE"
        )

    def lock_testrun(self, test_id):
        # Use a soft lock by default since some trackers do not support hard locks.
        return self.lock_test_run(test_id, hard=False)

    def unlock_testrun(self, test_id):
        return self.unlock_test_run(test_id)

    # --------------------------------------------------
    # TEST RUN FIELDS
    # --------------------------------------------------

    def get_test_run_fields(self, test_run_id):
        return self.ask_json(f"/cb/api/v3/items/{test_run_id}/fields") or {}

    def get_result_status(self, test_run_id):
        fields = self.get_test_run_fields(test_run_id)
        field = self._get_field_by_name(fields, "Result")
        return self._extract_choice_name(field)

    def get_test_case(self, test_run_id):
        fields = self.get_test_run_fields(test_run_id)
        field = self._get_field_by_name(fields, "Test Cases")
        return self._extract_table_first_reference(field)

    def get_test_case_id(self, test_run_id):
        ref = self.get_test_case(test_run_id)
        if isinstance(ref, dict):
            return ref.get("id")
        return None

    def get_test_case_tags(self, test_case_id):
        """Fetch test case item and extract Tags custom field.
        
        Returns list of tag names, e.g., ['FULL', 'COVID', 'ANTI']
        """
        if not test_case_id:
            return []
        
        try:
            test_case = self.ask_json(f"/cb/api/v3/items/{test_case_id}")
            if not test_case:
                return []
            
            custom_fields = test_case.get("customFields", [])
            for field in custom_fields:
                if field.get("name") == "Tags":
                    values = field.get("values", [])
                    tags = []
                    for value in values:
                        if isinstance(value, dict) and "name" in value:
                            tags.append(value["name"])
                    return tags
        except Exception as e:
            self._log(f"Warning: Could not extract tags from test case {test_case_id}: {e}")
        
        return []

    def get_test_steps(self, test_run_id):
        fields = self.get_test_run_fields(test_run_id)
        field = self._get_field_by_name(fields, "Test Step Results")
        if not field:
            return []
        return field.get("values", [])

    def get_editable_field_definitions(self, test_run_id):
        sections = self._field_sections(self.get_test_run_fields(test_run_id))
        return sections["editableFields"]

    def get_editable_field_definition_map(self, test_run_id):
        return {field.get("name"): field for field in self.get_editable_field_definitions(test_run_id)}

    def checkout_runsteps(self, test_run_id):
        self.lock_testrun(test_run_id)
        try:
            steps = self.get_test_steps(test_run_id)
            self._log(f"Retrieved test run {test_run_id} with {len(steps)} steps")
            return steps
        except Exception:
            try:
                self.unlock_testrun(test_run_id)
            except Exception as unlock_err:
                self._log(f"Warning: failed to unlock test run {test_run_id}: {unlock_err}")
            raise

    # --------------------------------------------------
    # STEP UPDATE HELPERS
    # --------------------------------------------------

    def update_test_steps(self, test_steps, result, actual_result):
        updated_steps = copy.deepcopy(test_steps)

        for row in updated_steps:
            for field in row:
                field_name = field.get("name", "").strip().lower()
                if field_name == "result":
                    field["value"] = result
                elif field_name in ("actual result", "actual text"):
                    field["value"] = actual_result

        return updated_steps

    # --------------------------------------------------
    # ATTACHMENTS
    # --------------------------------------------------

    def upload_attachment(self, item_id, file_path, description=None):
        filename = os.path.basename(file_path)

        with open(file_path, "rb") as f:
            files = {"file": (filename, f)}
            headers = {"Accept": "application/json"}

            response = self.ask(
                f"/cb/api/v3/items/{item_id}/attachments",
                method="POST",
                files=files,
                headers=headers
            )

        if not response.content:
            return None
        return response.json()

    def upload_attachments(self, item_id, attachments):
        uploaded = []

        for attachment in attachments or []:
            file_path = attachment.get("path")
            if not file_path or not os.path.isfile(file_path):
                continue

            label = attachment.get("label") or os.path.basename(file_path)
            description = attachment.get("description")

            response = self.upload_attachment(
                item_id=item_id,
                file_path=file_path,
                description=description
            )

            attachment_id = None
            if isinstance(response, dict):
                attachment_id = response.get("id") or response.get("attachmentId")

            uploaded.append({
                "id": attachment_id,
                "path": file_path,
                "label": label,
                "description": description,
                "response": response
            })

        return uploaded

    def create_attachment_link(self, attachment_id, label="Execution Report"):
        return (
            f'<a href="{self.base_url}/cb/attachment/{attachment_id}">'
            f"{label}</a>"
        )

    # --------------------------------------------------
    # CUSTOM FIELD BUILDERS
    # --------------------------------------------------

    def build_custom_fields(self, test_run_id, field_values):
        """
        field_values: dict of field-name -> desired value
        Returns customFields payload entries using live field definitions.
        """
        if not field_values:
            return []

        field_map = self.get_editable_field_definition_map(test_run_id)
        custom_fields = []

        for field_name, value in field_values.items():
            field_def = field_map.get(field_name)
            if not field_def:
                self._log(f"Editable field not found on test run {test_run_id}: {field_name}")
                continue

            custom_field = {
                "fieldId": field_def["fieldId"],
                "name": field_def["name"],
                "type": field_def["type"],
                "value": value
            }
            custom_fields.append(custom_field)

        return custom_fields

    def normalize_result_value(self, result):
        if not result:
            return "FAILED"

        value = str(result).strip().lower()

        mapping = {
            "passed": "PASSED",
            "pass": "PASSED",
            "failed": "FAILED",
            "fail": "FAILED",
            "not run": "NOT_RUN",
            "not_run": "NOT_RUN",
            "blocked": "BLOCKED"
        }
        return mapping.get(value, str(result).upper().replace(" ", "_"))

    # --------------------------------------------------
    # CHECK-IN / UPDATE TEST RUN
    # --------------------------------------------------

    def update_test_run_result(self, test_run_id, test_case_ref, result, step_results=None,
                               custom_fields=None, conclusion=None, run_time=None):
        model = {
            "testCaseReference": {
                "id": test_case_ref["id"],
                "type": test_case_ref.get("type", "TrackerItemReference")
            },
            "result": self.normalize_result_value(result)
        }

        if conclusion is not None:
            model["conclusion"] = conclusion

        if run_time is not None:
            model["runTime"] = run_time

        if custom_fields:
            model["customFields"] = custom_fields

        if step_results is not None:
            # Note: the Codebeamer REST API for updating testruns does not accept
            # a "testStepResults" field in this request model for some server
            # versions. Avoid sending it to prevent JSON parse errors.
            self._log("Skipping inclusion of testStepResults in update payload")

        payload = {
            "parentResultPropagation": True,
            "updateRequestModels": [model]
        }

        return self.ask_json(
            f"/cb/api/v3/testruns/{test_run_id}",
            method="PUT",
            json=payload
        )

    def checkin_runsteps(self, test_run_id, steps, result=None, actual_result=None,
                         extra_field_values=None, conclusion=None, run_time=None):
        try:
            test_case_ref = self.get_test_case(test_run_id)
            if not test_case_ref or not test_case_ref.get("id"):
                raise CodebeamerError(f"Could not resolve test case reference for test run {test_run_id}")

            if result is None:
                result = self.get_result_status(test_run_id) or "FAILED"

            updated_steps = steps
            if actual_result is not None and steps:
                updated_steps = self.update_test_steps(
                    test_steps=steps,
                    result=result,
                    actual_result=actual_result
                )

            custom_fields = self.build_custom_fields(test_run_id, extra_field_values)

            return self.update_test_run_result(
                test_run_id=test_run_id,
                test_case_ref=test_case_ref,
                result=result,
                step_results=updated_steps,
                custom_fields=custom_fields,
                conclusion=conclusion,
                run_time=run_time
            )
        finally:
            try:
                self.unlock_testrun(test_run_id)
            except Exception as unlock_err:
                self._log(f"Warning: failed to unlock test run {test_run_id}: {unlock_err}")