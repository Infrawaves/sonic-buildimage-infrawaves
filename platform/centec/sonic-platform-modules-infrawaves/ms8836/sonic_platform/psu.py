#!/usr/bin/env python
#############################################################################
# infrawaves ms8836
#
# Module contains an implementation of SONiC Platform Base API and
# provides the PSU status which are available in the platform
#
#############################################################################
import os
from collections import namedtuple

try:
    from sonic_platform_base.psu_base import PsuBase
except ImportError as e:
    raise ImportError(str(e) + "- required module not found")
#TODO 需要确认psu是否支持PMBus
class Psu(PsuBase):
    """infrawaves ms8836 Platform-specific PSU class"""
    PSUInfo = namedtuple("PSUInfo", ["name", "bus", "addr"])
    #TODO 待根据实际情况修改具体6个psu各自的名称、i2c总线号、i2c设备地址
    PSU_INFOS = [
    PSUInfo(name="PSU-1", bus=0, addr=0x58),
    PSUInfo(name="PSU-2", bus=1, addr=0x58),
    PSUInfo(name="PSU-3", bus=2, addr=0x58),
    PSUInfo(name="PSU-4", bus=3, addr=0x58),
    PSUInfo(name="PSU-5", bus=4, addr=0x58),
    PSUInfo(name="PSU-6", bus=5, addr=0x58),
    ]
    def __init__(self, index):
        PsuBase.__init__(self)
        self.psu_index = index
        self.name = self.PSU_INFOS[index].name

    def get_name(self):
        return self.name
    
    def get_presence(self):
        # TODO 数据源待硬件确认,临时返 False
        return False
    
    def get_powergood_status(self):
        # TODO 数据源待硬件确认,临时返 False
        return False