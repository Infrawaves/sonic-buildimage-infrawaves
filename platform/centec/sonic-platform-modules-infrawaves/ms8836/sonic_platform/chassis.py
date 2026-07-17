#!/usr/bin/env python
#
# Name: chassis.py, version: 1.0
#
# Description: Module contains the definitions of SONiC platform APIs 
#

try:
    import os
    from sonic_platform_base.chassis_base import ChassisBase
    #TODO release after developed
    #from sonic_platform.sfp import Sfp
    from sonic_platform.fan_drawer import FanDrawer
    #from sonic_platform.psu import Psu
    from sonic_platform.thermal import Thermal
    #from sonic_platform.eeprom import Eeprom
except ImportError as e:
    raise ImportError(str(e) + "- required module not found")
#TODO update accurate num
#项目自定义变量名
NUM_FAN_TRAY = 15
NUM_THERMAL = 10
NUM_PSU = 6

#SONiC官方定义的变量名 
USR_SHARE_SONIC_PATH = "/usr/share/sonic"
HOST_DEVICE_PATH = USR_SHARE_SONIC_PATH + "/device"
CONTAINER_PLATFORM_PATH = USR_SHARE_SONIC_PATH + "/platform"
#无官方定义但约定俗成的变量名
REBOOT_CAUSE_DIR = "/host/reboot-cause/"
REBOOT_CAUSE_FILE = os.path.join(REBOOT_CAUSE_DIR, "reboot-cause.txt")

class Chassis(ChassisBase):

    def __init__(self):
        ChassisBase.__init__(self)
        #fan drawers + fans
        for i in range(NUM_FAN_TRAY):
            drawer = FanDrawer(i)
            self._fan_drawer_list.append(drawer)
            self._fan_list.extend(drawer.get_all_fans())
        #thermals
        for i in range(NUM_THERMAL):
            self._thermal_list.append(Thermal(i))