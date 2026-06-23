
from __future__ import absolute_import
from __future__ import print_function
import serial
import serial.tools.list_ports

def list_serial_ports():
    port_names = []
    ports = serial.tools.list_ports.comports()
    for port in ports:
        print(str(port.device))
        port_names.append(str(port.device))
    return port_names
        
        