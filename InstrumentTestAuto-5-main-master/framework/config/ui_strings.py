from framework.config.dynamic_config import DynamicConfig
from framework.config.dynamic import Dynamic
from framework.config.ui_version import UI_NEW, UI_OLD


class UI_STRINGS(DynamicConfig):
    """
    Class variables for various "constant" strings that actually vary depending on which software the instrument boots
    up with. Although these are declared as Dynamic the DynamicConfig parent class ensures that these always behave as
    strings when referenced in test code.
    """
    ADD_LOT_MODAL = Dynamic({UI_OLD: "Lot Calibration File not", UI_NEW: 'EVENT:{SOURCE:GUI,ID:0,NAME:Install'})
    CANCEL_TEST_PROGRESS = Dynamic(
        {UI_OLD: 'SOURCE:GUI,ID:0,NAME:Cancel Test', UI_NEW: 'SOURCE:GUI,ID:0,NAME:Cancel test'})
    CONFIRM_ASSAY_UNITS_GUI = Dynamic({UI_OLD: 'NAME:Confirm Assay Units', UI_NEW: 'NAME:Confirm measurement units'})
    CONFIRM_NEW_PASSWORD = Dynamic({UI_OLD: 'EVENT:{SOURCE:GUI,ID:0,NAME:Change Password, PAYLOAD:{Proceed with new',
                                    UI_NEW: 'EVENT:{SOURCE:GUI,ID:0,NAME:Change password, PAYLOAD:{Do you want to continue'})
    CONFIRM_PATIENT_DETAILS = Dynamic({UI_OLD: 'NAME:Confirm Patient Details', UI_NEW: 'NAME:Confirm patient details'})
    CONFIRM_TST_SAMPLE_TYPE_SCREEN = Dynamic(
        {UI_OLD: 'NAME:Confirm Test and Sample Type', UI_NEW: 'NAME:Confirm test and sample type'})
    CONFIRM_TST_TYPE = Dynamic({UI_OLD: 'NAME:Confirm Test Type', UI_NEW: 'NAME:Confirm test type'})
    CONNECT_LOGIN_FAILED = Dynamic(
        {UI_OLD: 'Login Failed, PAYLOAD:{Incorrect user ID or password. Wait 10 seconds and try again.}',
         UI_NEW: 'Logon failed, PAYLOAD:{Incorrect user ID or password. Wait 10 seconds and try again.}'})
    DISCARD_CHANGES = Dynamic({UI_OLD: 'SOURCE:GUI,ID:0,NAME:Discard', UI_NEW: 'SOURCE:GUI,ID:0,NAME:Discard changes'})
    ERROR_119_TEXT = Dynamic({
                                 UI_OLD: "EVENT:{SOURCE:GUI,ID:119,NAME:Instrument Error, PAYLOAD:{Instrument has experienced a problem and test result cannot be displayed. Press and hold power button to turn off, and then turn on again. If problem persists, contact Customer Service.",
                                 UI_NEW: "SOURCE:GUI,ID:119,NAME:Instrument error, PAYLOAD:{An error occurred on the instrument. Test result cannot be displayed. Press and hold the power button to turn off, and then turn on again. If the problem persists, contact Roche Support."})
    ERROR_INSUFFICIENT_SAMPLE_GUI = Dynamic(
        {UI_OLD: 'SOURCE:GUI,ID:42,NAME:Insufficient Sample', UI_NEW: 'SOURCE:GUI,ID:42,NAME:Insufficient sample'})
    ERROR_SAMPLE_ERROR_GUI = "SOURCE:GUI,ID:38,NAME:Sample"
    ERROR_TEST_OPERATION_GUI = Dynamic({UI_OLD: 'EVENT:{SOURCE:GUI,ID:108,NAME:Test Operation Error',
                                        UI_NEW: 'EVENT:{SOURCE:GUI,ID:108,NAME:Test error'})
    GENERAL_SELFTEST_ERROR_GUI = "rror, PAYLOAD:{Testing"
    GENERAL_USER_NAME = Dynamic({UI_OLD: "General User", UI_NEW: "General user"})
    HEATER_MONITOR_ERROR = Dynamic({UI_OLD: 'EVENT:{SOURCE:GUI,ID:33,NAME:Temperature Error',
                                    UI_NEW: 'EVENT:{SOURCE:GUI,ID:33,NAME:Temperature error'})
    INCORRECT_PASSWORD = Dynamic({UI_OLD: 'Login Failed, PAYLOAD:{Incorrect password. Wait 10 seconds and try again.}',
                                  UI_NEW: 'Logon failed, PAYLOAD:{Incorrect password. Wait 10 seconds and try again.}'})
    INSTRUMENT_DATE_ERROR = Dynamic(
        {UI_OLD: "Instrument Date Error", UI_NEW: "EVENT:{SOURCE:GUI,ID:67,NAME:Instrument date error"})
    INVALID_LOT_FILE_GUI = Dynamic({UI_OLD: 'SOURCE:GUI,ID:0,NAME:Invalid Lot Cal File, PAYLOAD:{Invalid Lot Cal File}',
                                    UI_NEW: 'SOURCE:GUI,ID:0,NAME:Invalid lot cal. file, PAYLOAD:{Invalid lot cal. file}'})
    INVALID_PASSWORD = Dynamic({
                                   UI_OLD: 'EVENT:{SOURCE:GUI,ID:0,NAME:Login Failed, PAYLOAD:{Incorrect password. Wait 10 seconds and try again.}}',
                                   UI_NEW: 'EVENT:{SOURCE:GUI,ID:0,NAME:Logon failed, PAYLOAD:{Incorrect password. Wait 10 seconds and try again.}}'})
    INVALID_PASSWORD_DIFFERENT = Dynamic({
                                             UI_OLD: 'EVENT:{SOURCE:GUI,ID:0,NAME:Invalid Password, PAYLOAD:{All passwords must be different. Please try a different password.}}',
                                             UI_NEW: 'EVENT:{SOURCE:GUI,ID:0,NAME:Invalid password, PAYLOAD:{All passwords must be different'})
    INVALID_PRAC = Dynamic({
                               UI_OLD: "EVENT:{SOURCE:GUI,ID:0,NAME:Password Reset Code Expired, PAYLOAD:{Password reset code expired or already used. Repeat the forgotten password process to obtain a new code.}}",
                               UI_NEW: "EVENT:{SOURCE:GUI,ID:0,NAME:Password reset code expired, PAYLOAD:{Password reset code has expired or was already used. Repeat the forgotten password process to obtain a new code.}}"})
    LOT_ALREADY_INSTALLED = Dynamic({UI_OLD: "Strip Lot Already Installed", UI_NEW: "Test strip lot already installed"})
    MODAL_ERROR_002_GUI = Dynamic({UI_OLD: 'Door opened during test', UI_NEW: 'SOURCE:GUI,ID:2'})
    MODAL_ERROR_003_GUI = Dynamic({UI_OLD: 'SOURCE:GUI,ID:3', UI_NEW: 'SOURCE:GUI,ID:3,NAME:No test strip detected'})
    MODAL_ERROR_007_GUI = Dynamic(
        {UI_OLD: 'SOURCE:GUI,ID:7,NAME:Test Strip Detected', UI_NEW: 'SOURCE:GUI,ID:7,NAME:Test strip detected'})
    MODAL_ERROR_016_GUI = Dynamic(
        {UI_OLD: 'SOURCE:GUI,ID:16,NAME:Test Timeout', UI_NEW: 'SOURCE:GUI,ID:16,NAME:Test timeout'})
    MODAL_ERROR_019_GUI = Dynamic(
        {UI_OLD: 'SOURCE:GUI,ID:19,NAME:Hct Out of Range', UI_NEW: 'SOURCE:GUI,ID:19,NAME:HCT out of range'})
    MODAL_ERROR_051_GUI = Dynamic(
        {UI_OLD: 'SOURCE:GUI,ID:51,NAME:Sample Error', UI_NEW: 'SOURCE:GUI,ID:51,NAME:Sample error'})
    MODAL_ERROR_115_GUI_FULL = Dynamic(
        {UI_OLD: "EVENT:{SOURCE:GUI,ID:115,NAME:Instrument Error, PAYLOAD:{Testing has been disabled on this Instrument.",
         UI_NEW: "EVENT:{SOURCE:GUI,ID:115,NAME:Instrument error, PAYLOAD:{Testing was disabled on this instrument. Logon to view results history or turn off and try again. If the problem persists, contact Roche Support.}}"
         })

    NO_PATIENT_DETAILS = Dynamic({UI_OLD: 'NAME:No Patient Details', UI_NEW: 'NAME:No patient details'})
    OUT_OF_DATE_PRAC = Dynamic(
        {UI_OLD: 'Expired Password Reset Authorisation Code entered', UI_NEW: 'Password reset code expired'})
    PASSWORDS_DO_NOT_MATCH = Dynamic(
        {UI_OLD: 'EVENT:{SOURCE:GUI,ID:0,NAME:Confirmation Incorrect, PAYLOAD:{Confirmation Incorrect}}',
         UI_NEW: 'EVENT:{SOURCE:GUI,ID:0,NAME:Invalid confirmation, PAYLOAD:{Invalid confirmation}}'})
    QC_EXPIRED = Dynamic({UI_OLD: "Expired", UI_NEW: "SOURCE:GUI,ID:0,NAME:QC expired"})
    REPLACE_TEST_STRIP = Dynamic({UI_OLD: 'SOURCE:GUI,ID:0,NAME:Replace Test Strip, PAYLOAD:{Replace Test Strip now',
                                  UI_NEW: 'SOURCE:GUI,ID:0,NAME:Replace test strip, PAYLOAD:{Replace test strip now'})
    RESET_ADMIN_PASSWORD = Dynamic(
        {UI_OLD: 'Password reset requested', UI_NEW: 'EVENT:{SOURCE:GUI,ID:0,NAME:Reset Administrator password'})
    SELECT_SAMPLE_TYPE_SCREEN = Dynamic({UI_OLD: 'NAME:Select Sample Type', UI_NEW: 'NAME:Choose sample type'})
    SELFTEST_ERROR_GUI = 'EVENT:{SOURCE:GUI,ID:115,NAME:Instrument'
    TEMPERATURE_ERROR_SCREEN = Dynamic(
        {UI_OLD: 'EVENT:{SOURCE:GUI,ID:0,NAME:Temperature Error, PAYLOAD:{Temperature Error}}',
         UI_NEW: 'EVENT:{SOURCE:GUI,ID:0,NAME:Temperature error, PAYLOAD:{Temperature error}}'})
    ERROR_HEATER_START_TEMP_TOO_HIGH = 'EVENT:{SOURCE:GUI,ID:5,NAME:Temperature'
    UNITS_CHANGE_GUI = Dynamic(
        {UI_OLD: "NAME:Assay Units Change, PAYLOAD:", UI_NEW: 'EVENT:{SOURCE:GUI,ID:0,NAME:Measurement units change'})
    NUMBER_FORMAT_CONFIRMATION_INDICATOR = Dynamic({UI_OLD: "NAME:Confirm Number Format",
                                                    UI_NEW: "NAME:Confirm number format"})
    USER_CRITICAL_ACCESS = Dynamic({UI_OLD: "Critical Test Access", UI_NEW: "Emergency test access"})
    # Operator names as they appear in the audit log
    ADMIN_AUDIT_ROLE = 'Administrator'
    GENERAL_AUDIT_ROLE = Dynamic({UI_OLD: 'General User', UI_NEW: 'General user'})
    MANUFACTURER_AUDIT_ROLE = 'Manufacturer'
    INVALID_CREDENTIALS = Dynamic({UI_OLD: "Invalid Credentials", UI_NEW: "redentials"})
    TEST_TYPE_NOT_PERMITTED = Dynamic({UI_OLD: "Test Type Not Permitted", UI_NEW: "Test type not permitted"})
