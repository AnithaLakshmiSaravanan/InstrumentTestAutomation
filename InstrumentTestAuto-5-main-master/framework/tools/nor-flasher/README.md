# Raspberry PI external NOR-Flash tools

The Raspberry PI external NOR-Flash tools consist of two parts: 
* **Host loader**[filename:`norflash`]Build and run on the Raspberry PI, responsible for loading the target firmware, and sending the firmware image to target firmware
* **Target firmware**[filename:`8256_9538_Flash_stm32f7x7.bin`]: Build by IAREW, run on target MCU hardware, responsible for writing the firmware data to the external nor flash and generate CRC32 as requested by host loader 

The two parts shall work in pairs

## How to build the tools

__Host loader__ source code is `norflash.c` resided in this directory. In order to build the correct binary to run on Raspberry PI, it is easier start a terminal on Raspberry PI, and run following command:
> `cc norflash.c -g -I/usr/include/libusb-1.0/ -L/usr/local/lib -l stlink -l usb-1.0 -o norflash`

__Target firmware__ source code is reside in [instrument-firmware] project, it is a IAREW project, the project file is located in `8256_pociMcu_f7_compatible/Flash_Loader/FlashSTM32F7xx/build/FlashSTM32F7xxx.eww`. There is zipped source code and binary available on the Tag STLink_ExtNor_Flashloader.

## How to update the tools

__Target firmware__ can be updated in [instrument-firmware] project, after update, keep the map file we need to update the `norflash.c` with the correct value in the map file.

If __Target firmware__ has been modified, we must update the following #defines in the `norflash.c`

```c
......
// this is the address in target ram of the structure variable theFlashParams, taken from map file
#define THE_FLASH_PARAMS_ADDRESS		REALVALUE_IN_MAP_FILE

// this is the address in target ram of function FlashEraseWriteEntry, taken from map file
#define FLASH_ERASE_WRITE_ENTRY_ADDRESS	REALVALUE_IN_MAP_FILE

// this is the address in target ram of function FlashChecksumEntry, taken from map file
#define FLASH_CHECKSUM_ENTRY_ADDRESS	REALVALUE_IN_MAP_FILE
......
```
The `REALVALUE_IN_MAP_FILE` is the value in the linker map file, e.g. if the following information in the linker map file

```text
......
FlashChecksumEntry      0x20003b9d         Code  Gb  flash_loader_asm.o [1]
......
```
we need to define as

```c
......
// this is the address in target ram of function FlashChecksumEntry, taken from map file
#define FLASH_CHECKSUM_ENTRY_ADDRESS	0x20003b9d
......
```
