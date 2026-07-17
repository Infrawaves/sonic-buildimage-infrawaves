#!/usr/bin/env python

#############################################################################
# infrawaves ms8836
#
# Module contains an implementation of SONiC Platform Base API and
# provides the fan status which are available in the platform
#
#############################################################################

import os

try:
    from sonic_platform_base.fan_base import FanBase
except ImportError as e:
    raise ImportError(str(e) + "- required module not found")

#TODO 需要按实际情况修改cpld总线地址
FAN_CPLD_HWMON_DIR = "/sys/bus/i2c/devices/1-0001/hwmon/"
#TODO 可能在位标志为0，后续根据实际情况修改
FAN_PRESENT_VALUE = "1"
#TODO 风扇最大转速（转/分钟），后续根据实际情况修改
FAN_MAX_RPM = 10000

class Fan(FanBase):
    """Platform-specific Fan class"""
    _hwmon_path = None

    @staticmethod
    def _update_hwmon_path():
        try:
            entries = os.listdir(FAN_CPLD_HWMON_DIR)
            for e in entries:
                if e.startswith("hwmon"):
                    Fan._hwmon_path = os.path.join(FAN_CPLD_HWMON_DIR, e)
                    break
        except OSError:
            pass

    def __init__(self, fan_tray_index, fan_index=0):
        FanBase.__init__(self)
        self.fan_index = fan_index
        self.fan_tray_index = fan_tray_index
        if Fan._hwmon_path is None:
            Fan._update_hwmon_path()

    def get_name(self):
        fan_name = f"FAN-{self.fan_tray_index + 1}-{self.fan_index + 1}"
        return fan_name
    
    def get_presence(self):
        #cpld不存在，或者驱动还没加载起来
        if Fan._hwmon_path is None:
            return False
        presence_file = os.path.join(Fan._hwmon_path, "fan{}_present".format(self.fan_tray_index + 1))
        try:
            with open(presence_file) as f:
                return f.read().strip() == FAN_PRESENT_VALUE
        except (IOError, OSError):
            # 文件不存在（版本问题）或存在但读失败（硬件问题）
            return False
        
    def get_speed_tolerance(self):
        #TODO 容错百分比，暂定为10%，可以按需修改
        return 10
    
    def get_direction(self):
        #TODO 先默认前进后出，确认后按需修改
        return self.FAN_DIRECTION_EXHAUST
    
    def get_speed(self):
        #cpld不存在，或者驱动还没加载起来
        if Fan._hwmon_path is None:
            return 0
        speed_file = os.path.join(Fan._hwmon_path, "fan{}_input".format(self.fan_tray_index + 1))
        try:
            with open(speed_file) as f:
                rpm = int(f.read().strip())
        except (IOError, OSError, ValueError):
            # 文件不存在（版本问题）或存在但读失败（硬件问题）
            return 0
        percent = round(rpm / FAN_MAX_RPM * 100)
        return percent

    def get_target_speed(self):
        #cpld不存在，或者驱动还没加载起来
        if Fan._hwmon_path is None:
            return 0
        pwm_file = os.path.join(Fan._hwmon_path, "pwm{}".format(self.fan_tray_index + 1))
        try:
            with open(pwm_file) as f:
                pwm = int(f.read().strip())
        except (IOError, OSError, ValueError):
            # 文件不存在（版本问题）或存在但读失败（硬件问题）
            return 0
        percent = round(pwm / 255 * 100)#hwmon的pwm范围0-255
        return percent
    
    def get_status(self):
        #风扇的健康判定信息无法独立得到，只是综合其它的上报信息推算，所以这里只上报在位状态
        return self.get_presence()
    
    def set_speed(self, speed):
        # 控速由 fancontrol 守护进程负责,fan.py 不参与
        # 写一个 no-op 防止 thermalctld 等上层意外调用时跟 fancontrol 抢 PWM
        return False
    
    def set_status_led(self, color):
        # 本项目中 LED 控制属于 fan_drawer 层职责,fan.py 不实现
        return False
