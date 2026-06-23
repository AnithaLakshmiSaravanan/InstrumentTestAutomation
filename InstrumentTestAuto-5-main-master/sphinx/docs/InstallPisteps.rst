.. _Setup-Raspberry-Pi:

Setup Raspberry Pi
##################

Requirements
************

#. You must be able to write to an SD card

   * On Windows you can use Win32DiskImager

#. Raspberry Pi 3 - Model B
#. 16Gb Pi Compatible SD card
#. Keyboard
#. Mouse
#. Raspberry Pi case
#. Raspberry Pi power supply
#. Network cable
#. Monitor
#. ST-Link/V2 ISOL
#. FTDI 3v3 USB to Serial
#. Download Raspian https://www.raspberrypi.org/downloads/raspbian/

   * Desktop version allows for Remote Desktop GUI
   * If you are happy with SSH then the non Desktop Version is fine
   * Once the Pi is setup the keyboard mouse and monitor are no longer required

Procedure
*********

#. Write Raspian to the SD card

#. Plug the SD card, Mouse, Keyboard, Network cable and monitor in:

   https://www.raspberrypi.org/learning/hardware-guide/quickstart/

#. When the Pi has booted Open a Terminal and on the command line type::
   
    sudo apt-get update
    sudo apt-get upgrade
    sudo pip install -U pyserial

   Press [Y] to confirm update

#. Optionally, install Remote Desktop::

       sudo apt-get install tightvncserver
       sudo apt-get install xrdp

#. Change the Default Pi password::

    sudo raspi-config

#. In the raspian config interface

    * Set the hostname (must be unique)
    * Set the timezone in localization options
    * Enable SSH in Interfacing Options
    * Exit the raspi-config

#. Reboot the Pi::

    sudo reboot now

#. Open a terminal::
    
    sudo nano /etc/dhcpcd.conf
 
#. Add the following to the end of the file. Where n is the assigned IP and x is the gateway on your network::

    static ip_address=n/24
    static routers=x
    static domain_name_servers=8.8.8.8

#. Save and close the editor::

    press Ctrl + O
    press Ctrl + X

#. Restart dhcpcd with::

       sudo service dhcpcd restart 
       sudo ifdown eth0; sudo ifup eth0

#. Confirm with Putty or other SSH tool that you can connect to the Pi.

   * Once connected test the setup using::
     
        ifconfig

#. The output should be similar to:

     .. figure:: images/ifconfig.png
        :height: 49px
        :width: 580px
        :scale: 100%
        :alt: ifconfig result
        :align: center

#. Set the IP and note the IP against the hostname for later.

#. Update The Slave IP Address register with HWaddr, IP and hostname

#. Using SHH to connected to the Pi::
      
    sudo apt-get update
    sudo apt-get install cmake
    sudo apt-get install libusb-1.0-0-dev

   .. note:: The following is extremely rough draft and does not cater for the updated sourcecode that will be required.
    
#. Setup the Serial ports to run the breakout test board::

      https://spellfoundry.com/2016/05/29/configuring-gpio-serial-port-raspbian-jessie-including-pi-3/
      sudo nano /boot/config.txt
      add the line (at the bottom)
      enable_uart=1
      sudo systemctl stop serial-getty@ttyS0.service
      sudo systemctl disable serial-getty@ttyS0.service
      sudo nano /boot/cmdline.txt
      remove the line: console=serial0,115200
      sudo reboot now

#. Swap ports on Pi::

      sudo nano /boot/config.txt
      and add:
      dtoverlay=pi3-miniuart-bt
      sudo nano reboot now
      ls -l /dev confirm aliases
      
     .. note:: add image

#. TODO PROVIDE LINK TO SOURCE CODE FOR MODIFIED STLINK AND UPDATE TO RE COMPILE FROM AMMENDED SOURCES

#. To install default version from source::

      mkdir ~/proj
      cd ~/proj
      git clone https://github.com/texane/stlink stlink-repo
      cd stlink-repo
      make release
      make package
      cd build/Release
      sudo dpkg -i stlink-*
      sudo ldconfig
      sudo apt-get install pylint
      sudo pip install nose
      sudo pip install sphinx
      sudo pip install sphinx_rtd_theme
      sudo reboot now

 
#. Self documenting required installation for PDF::

    sudo apt-get install texlive-latex-recommended
    sudo apt-get install texlive-latex-extra
    sudo apt-get install texlive-fonts-recommended
    sudo apt-get install latexmk (for make latexpdf)

#. Setup and Configure Jenkins following :ref:`Jenkins Configuration <Jenkins-Configuration>`

