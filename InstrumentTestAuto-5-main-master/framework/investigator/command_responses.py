""" Re-usable command lookup facility

Here we define automatically determined responses for given commands, for "happy path" functioning.

Scripts can be written simply by their command names, and using this lookup, wait_for_serial_output
 parameters can automatically be populated and adjusted.
"""

OK_S = "OK_STATUS"
M_IDLE = "MEAS_STATE_IDLE"
XMSG_CC = "XMSG_COMMAND_COMPLETE"
WFV = "wait_for_value"

"""
Response objects are used as keyword parameters to the "wait_for_serial_output" function
"""
RESPONSES = {
    # Examples of fixed responses
    "HTR": {WFV: M_IDLE},
    "FAN": {WFV: M_IDLE},

    # Additional fixed parameters
    "SPECTRO_SCAN_SELF_TEST": {
        WFV: "XMSG_SPECTRO_SCAN_SELF_T",
        "timeout": 80},

    # Example of generated response
    "DELAY": {
        # Command-complete, _specifically_ from 'dxWaitObject' (the delay event)
        WFV: "NAME:XMSG_COMMAND_COMPLETE, PAYLOAD:{SOURCE:dxWaitObject}",
        # Timeout calculated from DELAY's value, with an extra half-second
        "timeout": lambda args: int(args[0])/1000+500,
    },
}


def lookup(cmd, args):
    cmd = cmd.upper()
    res = RESPONSES[cmd]

    for property,handle in res.items():
        if callable(handle):
            res[property] = handle(args)

    return res
