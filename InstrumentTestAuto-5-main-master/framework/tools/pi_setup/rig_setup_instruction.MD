# Configuring Raspberry pi 3 for use on a CI rig

## Raspbian Image Preparation

* Images in general are accessible on Pi's page
    * <https://www.raspberrypi.org/downloads/raspberry-pi-os/>

* Get the OS image (Raspberry Pi OS (32-bit) with desktop and recommended software)
    * <https://downloads.raspberrypi.org/raspios_full_armhf_latest>

* SD card writing instruction:
    * <https://www.raspberrypi.org/documentation/installation/installing-images/windows.md>

* Get the image writing tool (for PC):
    * <https://www.balena.io/etcher/>

* Write the image to the SD card using image writing tool

The following examples assume SD card mapped as `D:`

* Create an empty file "SSH" in root folder to enable pi to be accessed via SSH
* and copy files from freya


```bat
copy NUL D:\SSH

git clone https://github.com/Roche-Lumira/InstrumentTestAuto.git
cd freyaCI.git

xcopy framework\tools\pi_setup\pip_package_lists\python2_requirements.txt D:\rig_install\pip_package_lists\

xcopy framework\tools\pi_setup\pip_package_lists\python3_requirements.txt D:\rig_install\pip_package_lists\

xcopy framework\tools\plugins\rednose.py D:\rig_install\plugins\

xcopy framework\tools\pi_setup\default_config\uut_config.ini D:\rig_install\default_config\
```

* Copy files from an existing card image
```bat
cd <source_folder>

xcopy st-flash D:\rig_install\st-flash\

xcopy libstlink-shared.so D:\rig_install\st-flash\

xcopy libstlink-shared.so.1 D:\rig_install\st-flash\
```
    
    
* Connect the pi to the local network
    * login to the pi via ssh
    * host: raspberrypi.local, p/w: raspberry

## On the Pi

```sh
# Change password, where <newpassword> is chosen password
passwd raspberry <newpassword>
```

* Enable the SPI/I2C:
    * Run sudo raspi-config
    * Use the down arrow to select 5 Interfacing Options
    * Arrow down to SPI
    * Select yes when it asks you to enable SPI
    * Arrow down to I2C
    * Select yes when it asks you to enable I2C
    * Use the right arrow to select the \<Finish\> button
    * Select yes when prompted to reboot
        
* Install ST-Link driver:

```sh
# Install ST-Link driver

sudo apt-get update
sudo apt-get install -y cmake libusb-1.0-0-dev
mkdir ~/proj
cd ~/proj
git clone https://github.com/texane/stlink stlink-repo
cd stlink-repo
make
cd bin
sudo cp st-* /usr/local/bin

# Copy ST-flash utility

sudo mv /boot/rig_install/st-flash/libstlink-shared* /usr/local/lib
sudo mv /boot/rig_install/st-flash/st-flash /usr/local/bin
cd /usr/local/bin  

ldconfig

# Install scipy dependencies for pip install

sudo apt-get install -y libblas-dev liblapack-dev libatlas-base-dev gfortran

# Increase Pi's swap file size to 2GB - required for scipy install (build) via pip

sudo sed -i 's/CONF_SWAPSIZE=.*/CONF_SWAPSIZE=2048/' /etc/dphys-swapfile

sudo /etc/init.d/dphys-swapfile restart

# Install required python packages

sudo pip2 install -vv -r /boot/rig_install/pip_package_lists/python2_requirements.txt
sudo pip3 install -vv -r /boot/rig_install/pip_package_lists/python3_requirements.txt
 
# Restore Pi's default swap file size to 100MB

sudo sed -i 's/CONF_SWAPSIZE=.*/CONF_SWAPSIZE=100/' /etc/dphys-swapfile

sudo /etc/init.d/dphys-swapfile restart

# Override installed rednose package with custom version which provides
# test verdict (PASS/FAIL/ERROR) used by jama_test_manager tool

sudo mv /usr/local/lib/python2.7/dist-packages/rednose.py /usr/local/lib/python2.7/dist-packages/_OLD_.rednose.py
sudo rm rednose.py /usr/local/lib/python2.7/dist-packages/rednose.pyc

sudo cp /boot/rig_install/plugins/rednose.py /usr/local/lib/python2.7/dist-packages

# Set default rig configuration

sudo cp /boot/rig_install/default_config/uut_config.ini /opt/
sudo chown pi /opt/uut_config.ini

# Install Java

sudo apt-get install -y openjdk-11-jre
java –version
```

## Setup Jenkins Agent
* <https://www.gdcorner.com/2019/12/27/JenkinsHomeLab-P2-LinuxAgents.html>
