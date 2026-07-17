#!/usr/bin/env python

#############################################################################
# infrawaves ms8836
#
# Thermal contains an implementation of SONiC Platform Base API and
# provides the thermal device status which are available in the platform
#
#############################################################################

import os
import os.path
from collections import namedtuple
try:
    from sonic_platform_base.thermal_base import ThermalBase
except ImportError as e:
    raise ImportError(str(e) + "- required module not found")


class Thermal(ThermalBase):
    """Platform-specific Thermal class"""
    ThermalInfo = namedtuple("ThermalInfo", ["name", "bus", "addr", "ss_index"])
    #TODO 待根据实际情况修改具体十个thermal各自的名称、i2c总线号、i2c设备地址、hwmon设备内部索引
    THERMAL_INFOS = [
    ThermalInfo(name="ASIC0_0", bus=0, addr=0x49, ss_index=1),
    ThermalInfo(name="ASIC0_1", bus=0, addr=0x4a, ss_index=1),
    ThermalInfo(name="ASIC1_0", bus=2, addr=0x48, ss_index=1),
    ThermalInfo(name="ASIC1_1", bus=2, addr=0x49, ss_index=1),
    ThermalInfo(name="ASIC2_0", bus=2, addr=0x4c, ss_index=1),
    ThermalInfo(name="ASIC2_1", bus=3, addr=0x48, ss_index=1),
    ThermalInfo(name="ASIC3_0", bus=3, addr=0x49, ss_index=1),
    ThermalInfo(name="ASIC3_1", bus=4, addr=0x48, ss_index=1),
    ThermalInfo(name="FAN_BOX_0", bus=4, addr=0x49, ss_index=1),
    ThermalInfo(name="FAN_BOX_1", bus=5, addr=0x4c, ss_index=1),
    ]

    def __init__(self, thermal_index):
        self.index = thermal_index
        self.ss_key = self.THERMAL_INFOS[self.index].name
        self.ss_index = self.THERMAL_INFOS[self.index].ss_index

        bus = self.THERMAL_INFOS[self.index].bus
        addr = self.THERMAL_INFOS[self.index].addr
        hwmon_dir = f"/sys/bus/i2c/devices/{bus}-{addr:04x}/hwmon"
        self.hwmon_path = None
        try:
            entries = os.listdir(hwmon_dir)
            if entries:
                self.hwmon_path = os.path.join(hwmon_dir, entries[0])
        except OSError:
            pass

        #防止硬件不支持相关门限，预留默认值
        self.high_threshold = float(112)
        self.low_threshold = float(0)
        self.high_critical_threshold = float(112)
        self.low_critical_threshold = float(0)

    def __read_txt_file(self, file_path):
        try:
            with open(file_path, 'r') as fd:
                data = fd.read()
                return data.strip()
        except IOError:
            raise IOError("Unable to open %s file !" % file_path)
        
    def __write_txt_file(self, file_path, value):
        try:
            with open(file_path, 'w') as fd:
                fd.write(str(value))
        except IOError:
            raise IOError("Unable to write %s file !" % file_path)
    
    def __get_temp(self, temp_file):
        if self.hwmon_path is None:
            raise IOError("thermal %s not present" % self.ss_key)
        temp_file_path = os.path.join(self.hwmon_path, temp_file)
        raw_temp = self.__read_txt_file(temp_file_path)
        temp = float(raw_temp)/1000
        return float("{:.3f}".format(temp))
    
    def __set_temp(self, attr, value_celsius):
        if self.hwmon_path is None:
            raise IOError("thermal %s not present" % self.ss_key)
        path = os.path.join(self.hwmon_path, attr)
        self.__write_txt_file(path, int(float(value_celsius) * 1000))

        
    def get_temperature(self):
        temp_file = f"temp{self.ss_index}_input"
        try:
            return self.__get_temp(temp_file)
        except IOError:
            return None
        
    def get_name(self):
        return self.ss_key
    
    def get_high_threshold(self):
        try:
            return self.__get_temp(f"temp{self.ss_index}_max")
        except IOError:
            return self.high_threshold   # 硬件不支持 → 用 __init__ 的默认值
        
    def set_high_threshold(self, temperature):
        try:
            self.__set_temp(f"temp{self.ss_index}_max", temperature)
            return True
        except IOError:
            self.high_threshold = float(temperature)    # 硬件不支持 → 更新到内存
            return True
    

    def get_low_threshold(self):
        try:
            return self.__get_temp(f"temp{self.ss_index}_min")
        except IOError:
            return self.low_threshold   # 硬件不支持 → 用 __init__ 的默认值
        
    def set_low_threshold(self, temperature):
        try:
            self.__set_temp(f"temp{self.ss_index}_min", temperature)
            return True
        except IOError:
            self.low_threshold = float(temperature)    # 硬件不支持 → 更新到内存
            return True

    def get_high_critical_threshold(self):
        try:
            return self.__get_temp(f"temp{self.ss_index}_crit")
        except IOError:
            return self.high_critical_threshold   # 硬件不支持 → 用 __init__ 的默认值
        
    def set_high_critical_threshold(self, temperature):
        try:
            self.__set_temp(f"temp{self.ss_index}_crit", temperature)
            return True
        except IOError:
            self.high_critical_threshold = float(temperature)    # 硬件不支持 → 更新到内存
            return True
    

    def get_low_critical_threshold(self):
        try:
            return self.__get_temp(f"temp{self.ss_index}_lcrit")
        except IOError:
            return self.low_critical_threshold   # 硬件不支持 → 用 __init__ 的默认值
        
    def set_low_critical_threshold(self, temperature):
        try:
            self.__set_temp(f"temp{self.ss_index}_lcrit", temperature)
            return True
        except IOError:
            self.low_critical_threshold = float(temperature)    # 硬件不支持 → 更新到内存
            return True

    def is_replaceable(self):
        return False                          # 传感器不可热插拔

    def get_presence(self):
        if self.hwmon_path is None:
            return False
        return os.path.isfile(
            os.path.join(self.hwmon_path, f"temp{self.ss_index}_input")
        )                                     # sysfs 文件在就算"在场"

    def get_status(self):
        return self.get_presence()            # 简单复用
