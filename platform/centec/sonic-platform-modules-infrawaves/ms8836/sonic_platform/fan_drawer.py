#!/usr/bin/env python

########################################################################
# infrawaves ms8836
#
# Module contains an implementation of SONiC Platform Base API and
# provides the Fan-Drawers' information available in the platform.
#
########################################################################

try:
    from sonic_platform_base.fan_drawer_base import FanDrawerBase
    from sonic_platform.fan import Fan
except ImportError as e:
    raise ImportError(str(e) + "- required module not found")

FAN_NUM_PER_FANTRAY = 1


class FanDrawer(FanDrawerBase):
    """infrawaves ms8836 Platform-specific FanDrawer class"""

    def __init__(self, fan_tray_index):
        FanDrawerBase.__init__(self)
        self.fan_tray_index = fan_tray_index
        for i in range(FAN_NUM_PER_FANTRAY):
            self._fan_list.append(Fan(fan_tray_index, i))

    def get_name(self):
        return "FanTray{}".format(self.fan_tray_index + 1)

    def set_status_led(self, color):
        #TODO LED在CPLD控制，不在风扇槽内部控制，暂时返回False，后续如果确认控制逻辑，可能将CPLD逻辑体现在这里
        return False
