package main

import (
	"fmt"
	"strconv"
	"strings"
	"time"

	"github.com/go-redis/redis"
	"github.com/k-sone/snmpgo"
)

const (
	CMD_PRIFIX_SPFSHOW     = "sfpshow eeprom --dom -p "
	TRANSCEIVER_INFO       = "TRANSCEIVER_INFO|"
	TRANSCEIVER_DOM_SENSOR = "TRANSCEIVER_DOM_SENSOR|"

	SNMP_OID_STATUES                                = "1.3.6.1.4.1.61169.3.2.1.1"
	SNMP_OID_INTERFACE_NAME                         = "1.3.6.1.4.1.61169.3.2.1.2"
	SNMP_OID_ADMIN_STATUS                           = "1.3.6.1.4.1.61169.3.2.1.3"
	SNMP_OID_OPER_STATUS                            = "1.3.6.1.4.1.61169.3.2.1.4"
	SNMP_OID_INTERFACE_INDEX                        = "1.3.6.1.4.1.61169.3.2.1.5"
	SNMP_OID_SYSTIME                                = "1.3.6.1.4.1.61169.3.2.1.6"
	SNMP_OID_MOD_MESSG                              = "1.3.6.1.4.1.61169.3.2.1.21" //模块厂商、模块PN、模块SN、模块温度。按顺序排列以”|“分隔
	SNMP_OID_ChannelMonitorValues_RX                = "1.3.6.1.4.1.61169.3.2.1.31" //模块各个通道的接收功率
	SNMP_OID_ChannelMonitorValues_TX                = "1.3.6.1.4.1.61169.3.2.1.32" //模块各个通道的发送功率
	SNMP_OID_Alarm_threshold_ChannelThresholdValues = "1.3.6.1.4.1.61169.3.2.1.24" //告警阈值1
	SNMP_OID_Alarm_threshold_ModuleThresholdValues  = "1.3.6.1.4.1.61169.3.2.1.25" //告警阈值2
)

const (
	MANUFACTUREF = "manufacturer" //"Vendor Name"
	MODEL        = "model"        //"Vendor PN"
	SERIAL       = "serial"       //"Vendor SN"

	TEMPERATURE_MOD = "temperature"

	RX1POWER_DOM = "rx1power"
	RX2POWER_DOM = "rx2power"
	RX3POWER_DOM = "rx3power"
	RX4POWER_DOM = "rx4power"
	RX5POWER_DOM = "rx5power"
	RX6POWER_DOM = "rx6power"
	RX7POWER_DOM = "rx7power"
	RX8POWER_DOM = "rx8power"

	TX1POWER_DOM = "tx1power"
	TX2POWER_DOM = "tx2power"
	TX3POWER_DOM = "tx3power"
	TX4POWER_DOM = "tx4power"
	TX5POWER_DOM = "tx5power"
	TX6POWER_DOM = "tx6power"
	TX7POWER_DOM = "tx7power"
	TX8POWER_DOM = "tx8power"

	RXPOWERHIGHALARM_DOM   = "rxpowerhighalarm"
	RXPOWERHIGHWARNING_DOM = "rxpowerhighwarning"
	RXPOWERLOWALARM_DOM    = "rxpowerlowalarm"
	RXPOWERLOWWARNING_DOM  = "rxpowerlowwarning"
	TXBIASHIGHALARM_DOM    = "txbiashighalarm"
	TXBIASHIGHWARNING_DOM  = "txbiashighwarning"
	TXBIASLOWALARM_DOM     = "txbiaslowalarm"
	TXBIASLOWWARNING_DOM   = "txbiaslowwarning"
	TXPOWERHIGHALARM_DOM   = "txpowerhighalarm"
	TXPOWERHIGHWARNING_DOM = "txpowerhighwarning"
	TXPOWERLOWALARM_DOM    = "txpowerlowalarm"
	TXPOWERLOWWARNING_DOM  = "txpowerlowwarning"

	TEMPHIGHALARM_DOM   = "temphighalarm"
	TEMPHIGHWARNING_DOM = "temphighwarning"
	TEMPLOWALARM_DOM    = "templowalarm"
	TEMPLOWWARNING_DOM  = "templowwarning"
	VCCHIGHALARM_DOM    = "vcchighalarm"
	VCCHIGHWARNING_DOM  = "vcchighwarning"
	VCCLOWALARM_DOM     = "vcclowalarm"
	VCCLOWWARNING_DOM   = "vcclowwarning"
)

const (
	VENDOR_NAME = "Vendor Name"
	VENDOR_PN   = "Vendor PN"
	VENDOR_SN   = "Vendor SN"
	TEMPERATURE = "Temperature"

	RX1POWER = "RX1Power"
	RX2POWER = "RX2Power"
	RX3POWER = "RX3Power"
	RX4POWER = "RX4Power"
	RX5POWER = "RX5Power"
	RX6POWER = "RX6Power"
	RX7POWER = "RX7Power"
	RX8POWER = "RX8Power"

	TX1POWER = "TX1Power"
	TX2POWER = "TX2Power"
	TX3POWER = "TX3Power"
	TX4POWER = "TX4Power"
	TX5POWER = "TX5Power"
	TX6POWER = "TX6Power"
	TX7POWER = "TX7Power"
	TX8POWER = "TX8Power"

	RXPOWERHIGHALARM   = "RxPowerHighAlarm"
	RXPOWERHIGHWARNING = "RxPowerHighWarning"
	RXPOWERLOWALARM    = "RxPowerLowAlarm"
	RXPOWERLOWWARNING  = "RxPowerLowWarning"
	TXBIASHIGHALARM    = "TxBiasHighAlarm"
	TXBIASHIGHWARNING  = "TxBiasHighWarning"
	TXBIASLOWALARM     = "TxBiasLowAlarm"
	TXBIASLOWWARNING   = "TxBiasLowWarning"
	TXPOWERHIGHALARM   = "TxPowerHighAlarm"
	TXPOWERHIGHWARNING = "TxPowerHighWarning"
	TXPOWERLOWALARM    = "TxPowerLowAlarm"
	TXPOWERLOWWARNING  = "TxPowerLowWarning"

	TEMPHIGHALARM   = "TempHighAlarm"
	TEMPHIGHWARNING = "TempHighWarning"
	TEMPLOWALARM    = "TempLowAlarm"
	TEMPLOWWARNING  = "TempLowWarning"
	VCCHIGHALARM    = "VccHighAlarm"
	VCCHIGHWARNING  = "VccHighWarning"
	VCCLOWALARM     = "VccLowAlarm"
	VCCLOWWARNING   = "VccLowWarning"
)

// func exec_get_message(intf string) string {
// 	var cmdstr string
// 	var stdout bytes.Buffer
// 	cmdstr = CMD_PRIFIX_SPFSHOW + intf

// 	cmd := exec.Command("bash", "-c", cmdstr)
// 	cmd.Stdout = &stdout
// 	err := cmd.Run()
// 	if err != nil {
// 		fmt.Println("error:\n", err.Error())
// 	}
// 	return stdout.String()
// }

func get_inportant_message(mode map[string]string,
	ChannelMonitorValues_RX map[string]string,
	ChannelMonitorValues_TX map[string]string,
	Alarm_threshold_ChannelThresholdValues map[string]string,
	Alarm_threshold_ModuleThresholdValues map[string]string, intf string) {

	//allmesg_list := strings.Split(*allmesg, "\n")

	stateDb := cmldbinfo.cmldbclient[CmlDbNo[STATE_DB]]
	infoKey := TRANSCEIVER_INFO + intf
	domKey := TRANSCEIVER_DOM_SENSOR + intf

	val_tmp, err := stateDb.HGetAll(infoKey).Result()
	if err != nil {
		fmt.Printf("can not get infoKey")
	} else {
		dom_tmp := stateDb.HGetAll(domKey).Val()

		mode[VENDOR_NAME] = val_tmp[MANUFACTUREF]
		mode[VENDOR_PN] = val_tmp[MODEL]
		mode[VENDOR_SN] = val_tmp[SERIAL]
		mode[TEMPERATURE] = dom_tmp[TEMPERATURE_MOD]

		if dom_tmp[RX1POWER_DOM] == "N/A" || dom_tmp[RX1POWER_DOM] == "" {
			ChannelMonitorValues_RX[RX1POWER] = "0"
		} else {
			ChannelMonitorValues_RX[RX1POWER] = dom_tmp[RX1POWER_DOM]
		}

		if dom_tmp[RX2POWER_DOM] == "N/A" || dom_tmp[RX2POWER_DOM] == "" {
			ChannelMonitorValues_RX[RX2POWER] = "0"
		} else {
			ChannelMonitorValues_RX[RX2POWER] = dom_tmp[RX2POWER_DOM]
		}

		if dom_tmp[RX3POWER_DOM] == "N/A" || dom_tmp[RX3POWER_DOM] == "" {
			ChannelMonitorValues_RX[RX3POWER] = "0"
		} else {
			ChannelMonitorValues_RX[RX3POWER] = dom_tmp[RX3POWER_DOM]
		}

		if dom_tmp[RX4POWER_DOM] == "N/A" || dom_tmp[RX4POWER_DOM] == "" {
			ChannelMonitorValues_RX[RX4POWER] = "0"
		} else {
			ChannelMonitorValues_RX[RX4POWER] = dom_tmp[RX4POWER_DOM]
		}

		if dom_tmp[RX5POWER_DOM] == "N/A" || dom_tmp[RX5POWER_DOM] == "" {
			ChannelMonitorValues_RX[RX5POWER] = "0"
		} else {
			ChannelMonitorValues_RX[RX5POWER] = dom_tmp[RX5POWER_DOM]
		}

		if dom_tmp[RX6POWER_DOM] == "N/A" || dom_tmp[RX6POWER_DOM] == "" {
			ChannelMonitorValues_RX[RX6POWER] = "0"
		} else {
			ChannelMonitorValues_RX[RX6POWER] = dom_tmp[RX6POWER_DOM]
		}

		if dom_tmp[RX7POWER_DOM] == "N/A" || dom_tmp[RX7POWER_DOM] == "" {
			ChannelMonitorValues_RX[RX7POWER] = "0"
		} else {
			ChannelMonitorValues_RX[RX7POWER] = dom_tmp[RX7POWER_DOM]
		}

		if dom_tmp[RX8POWER_DOM] == "N/A" || dom_tmp[RX8POWER_DOM] == "" {
			ChannelMonitorValues_RX[RX8POWER] = "0"
		} else {
			ChannelMonitorValues_RX[RX8POWER] = dom_tmp[RX8POWER_DOM]
		}

		if dom_tmp[TX1POWER_DOM] == "N/A" || dom_tmp[TX1POWER_DOM] == "" {
			ChannelMonitorValues_TX[TX1POWER] = "0"
		} else {
			ChannelMonitorValues_TX[TX1POWER] = dom_tmp[TX1POWER_DOM]
		}

		if dom_tmp[TX2POWER_DOM] == "N/A" || dom_tmp[TX2POWER_DOM] == "" {
			ChannelMonitorValues_TX[TX2POWER] = "0"
		} else {
			ChannelMonitorValues_TX[TX2POWER] = dom_tmp[TX2POWER_DOM]
		}

		if dom_tmp[TX3POWER_DOM] == "N/A" || dom_tmp[TX3POWER_DOM] == "" {
			ChannelMonitorValues_TX[TX3POWER] = "0"
		} else {
			ChannelMonitorValues_TX[TX3POWER] = dom_tmp[TX3POWER_DOM]
		}

		if dom_tmp[TX4POWER_DOM] == "N/A" || dom_tmp[TX4POWER_DOM] == "" {
			ChannelMonitorValues_TX[TX4POWER] = "0"
		} else {
			ChannelMonitorValues_TX[TX4POWER] = dom_tmp[TX4POWER_DOM]
		}

		if dom_tmp[TX5POWER_DOM] == "N/A" || dom_tmp[TX5POWER_DOM] == "" {
			ChannelMonitorValues_TX[TX5POWER] = "0"
		} else {
			ChannelMonitorValues_TX[TX5POWER] = dom_tmp[TX5POWER_DOM]
		}

		if dom_tmp[TX6POWER_DOM] == "N/A" || dom_tmp[TX6POWER_DOM] == "" {
			ChannelMonitorValues_TX[TX6POWER] = "0"
		} else {
			ChannelMonitorValues_TX[TX6POWER] = dom_tmp[TX6POWER_DOM]
		}

		if dom_tmp[TX7POWER_DOM] == "N/A" || dom_tmp[TX7POWER_DOM] == "" {
			ChannelMonitorValues_TX[TX7POWER] = "0"
		} else {
			ChannelMonitorValues_TX[TX7POWER] = dom_tmp[TX7POWER_DOM]
		}

		if dom_tmp[TX8POWER_DOM] == "N/A" || dom_tmp[TX8POWER_DOM] == "" {
			ChannelMonitorValues_TX[TX8POWER] = "0"
		} else {
			ChannelMonitorValues_TX[TX8POWER] = dom_tmp[TX8POWER_DOM]
		}

		Alarm_threshold_ChannelThresholdValues[RXPOWERHIGHALARM] = dom_tmp[RXPOWERHIGHALARM_DOM]
		Alarm_threshold_ChannelThresholdValues[RXPOWERHIGHWARNING] = dom_tmp[RXPOWERHIGHWARNING_DOM]
		Alarm_threshold_ChannelThresholdValues[RXPOWERLOWALARM] = dom_tmp[RXPOWERLOWALARM_DOM]
		Alarm_threshold_ChannelThresholdValues[RXPOWERLOWWARNING] = dom_tmp[RXPOWERLOWWARNING_DOM]
		Alarm_threshold_ChannelThresholdValues[TXBIASHIGHALARM] = dom_tmp[TXBIASHIGHALARM_DOM]
		Alarm_threshold_ChannelThresholdValues[TXBIASHIGHWARNING] = dom_tmp[TXBIASHIGHWARNING_DOM]
		Alarm_threshold_ChannelThresholdValues[TXBIASLOWALARM] = dom_tmp[TXBIASLOWALARM_DOM]
		Alarm_threshold_ChannelThresholdValues[TXBIASLOWWARNING] = dom_tmp[TXBIASLOWWARNING_DOM]
		Alarm_threshold_ChannelThresholdValues[TXPOWERHIGHALARM] = dom_tmp[TXPOWERHIGHALARM_DOM]
		Alarm_threshold_ChannelThresholdValues[TXPOWERHIGHWARNING] = dom_tmp[TXPOWERHIGHWARNING_DOM]
		Alarm_threshold_ChannelThresholdValues[TXPOWERLOWALARM] = dom_tmp[TXPOWERLOWALARM_DOM]
		Alarm_threshold_ChannelThresholdValues[TXPOWERLOWWARNING] = dom_tmp[TXPOWERLOWWARNING_DOM]

		Alarm_threshold_ModuleThresholdValues[TEMPHIGHALARM] = dom_tmp[TEMPHIGHALARM_DOM]
		Alarm_threshold_ModuleThresholdValues[TEMPHIGHWARNING] = dom_tmp[TEMPHIGHWARNING_DOM]
		Alarm_threshold_ModuleThresholdValues[TEMPLOWALARM] = dom_tmp[TEMPLOWALARM_DOM]
		Alarm_threshold_ModuleThresholdValues[TEMPLOWWARNING] = dom_tmp[TEMPLOWWARNING_DOM]
		Alarm_threshold_ModuleThresholdValues[VCCHIGHALARM] = dom_tmp[VCCHIGHALARM_DOM]
		Alarm_threshold_ModuleThresholdValues[VCCHIGHWARNING] = dom_tmp[VCCHIGHWARNING_DOM]
		Alarm_threshold_ModuleThresholdValues[VCCLOWALARM] = dom_tmp[VCCLOWALARM_DOM]
		Alarm_threshold_ModuleThresholdValues[VCCLOWWARNING] = dom_tmp[VCCLOWWARNING_DOM]

	}

	//var line int32
	// for _, one_line := range allmesg_list {

	// 	if strings.Contains(one_line, "Vendor Name") {
	// 		Vendor_name := strings.Split(one_line, ":")
	// 		mode[VENDOR_NAME] = strings.TrimSpace(Vendor_name[1])
	// 		continue
	// 	}

	// 	if strings.Contains(one_line, "Vendor PN") {
	// 		Vendor_PN := strings.Split(one_line, ":")
	// 		mode[VENDOR_PN] = strings.TrimSpace(Vendor_PN[1])
	// 		continue
	// 	}

	// 	if strings.Contains(one_line, "Vendor SN") {
	// 		Vendor_SN := strings.Split(one_line, ":")
	// 		mode[VENDOR_PN] = strings.TrimSpace(Vendor_SN[1])
	// 		continue
	// 	}

	// 	if strings.Contains(one_line, "Temperature") {
	// 		Temperature := strings.Split(one_line, ":")
	// 		mode[TEMPERATURE] = strings.TrimSpace(Temperature[1])
	// 		continue
	// 	}

	// 	if strings.Contains(one_line, "RX1Power") {
	// 		RX1Power := strings.Split(one_line, ":")
	// 		ChannelMonitorValues_RX[RX1POWER] = strings.TrimSpace(RX1Power[1])
	// 		continue
	// 	}

	// 	if strings.Contains(one_line, "RX2Power") {
	// 		RX2Power := strings.Split(one_line, ":")
	// 		ChannelMonitorValues_RX[RX2POWER] = strings.TrimSpace(RX2Power[1])
	// 		continue
	// 	}

	// 	if strings.Contains(one_line, "RX3Power") {
	// 		RX3Power := strings.Split(one_line, ":")
	// 		ChannelMonitorValues_RX[RX3POWER] = strings.TrimSpace(RX3Power[1])
	// 		continue
	// 	}

	// 	if strings.Contains(one_line, "RX4Power") {
	// 		RX4Power := strings.Split(one_line, ":")
	// 		ChannelMonitorValues_RX[RX4POWER] = strings.TrimSpace(RX4Power[1])
	// 		continue
	// 	}

	// 	if strings.Contains(one_line, "RX5Power") {
	// 		RX5Power := strings.Split(one_line, ":")
	// 		ChannelMonitorValues_RX[RX5POWER] = strings.TrimSpace(RX5Power[1])
	// 		continue
	// 	}

	// 	if strings.Contains(one_line, "RX6Power") {
	// 		RX6Power := strings.Split(one_line, ":")
	// 		ChannelMonitorValues_RX[RX6POWER] = strings.TrimSpace(RX6Power[1])
	// 		continue
	// 	}

	// 	if strings.Contains(one_line, "RX7Power") {
	// 		RX7Power := strings.Split(one_line, ":")
	// 		ChannelMonitorValues_RX[RX7POWER] = strings.TrimSpace(RX7Power[1])
	// 		continue
	// 	}

	// 	if strings.Contains(one_line, "RX8Power") {
	// 		RX8Power := strings.Split(one_line, ":")
	// 		ChannelMonitorValues_RX[RX8POWER] = strings.TrimSpace(RX8Power[1])
	// 		continue
	// 	}

	// 	// if strings.Contains(one_line, "TX1Bias") {
	// 	// 	TX1Bias := strings.Split(one_line, ":")
	// 	// 	ChannelMonitorValues_TX["TX1Bias"] = strings.TrimSpace(TX1Bias[1])
	// 	// 	continue
	// 	// }

	// 	if strings.Contains(one_line, "TX1Power") {
	// 		TX1Power := strings.Split(one_line, ":")
	// 		ChannelMonitorValues_TX[TX1POWER] = strings.TrimSpace(TX1Power[1])
	// 		continue
	// 	}

	// 	// if strings.Contains(one_line, "TX2Bias") {
	// 	// 	TX2Bias := strings.Split(one_line, ":")
	// 	// 	ChannelMonitorValues_TX["TX2Bias"] = strings.TrimSpace(TX2Bias[1])
	// 	// 	continue
	// 	// }

	// 	if strings.Contains(one_line, "TX2Power") {
	// 		TX2Power := strings.Split(one_line, ":")
	// 		ChannelMonitorValues_TX[TX2POWER] = strings.TrimSpace(TX2Power[1])
	// 		continue
	// 	}

	// 	// if strings.Contains(one_line, "TX3Bias") {
	// 	// 	TX3Bias := strings.Split(one_line, ":")
	// 	// 	ChannelMonitorValues_TX["TX3Bias"] = strings.TrimSpace(TX3Bias[1])
	// 	// 	continue
	// 	// }

	// 	if strings.Contains(one_line, "TX3Power") {
	// 		TX3Power := strings.Split(one_line, ":")
	// 		ChannelMonitorValues_TX[TX3POWER] = strings.TrimSpace(TX3Power[1])
	// 		continue
	// 	}

	// 	// if strings.Contains(one_line, "TX4Bias") {
	// 	// 	TX4Bias := strings.Split(one_line, ":")
	// 	// 	ChannelMonitorValues_TX["TX4Bias"] = strings.TrimSpace(TX4Bias[1])
	// 	// 	continue
	// 	// }

	// 	if strings.Contains(one_line, "TX4Power") {
	// 		TX4Power := strings.Split(one_line, ":")
	// 		ChannelMonitorValues_TX[TX4POWER] = strings.TrimSpace(TX4Power[1])
	// 		continue
	// 	}

	// 	// if strings.Contains(one_line, "TX5Bias") {
	// 	// 	TX5Bias := strings.Split(one_line, ":")
	// 	// 	ChannelMonitorValues_TX["TX5Bias"] = strings.TrimSpace(TX5Bias[1])
	// 	// 	continue
	// 	// }

	// 	if strings.Contains(one_line, "TX5Power") {
	// 		TX5Power := strings.Split(one_line, ":")
	// 		ChannelMonitorValues_TX[TX5POWER] = strings.TrimSpace(TX5Power[1])
	// 		continue
	// 	}

	// 	// if strings.Contains(one_line, "TX6Bias") {
	// 	// 	TX6Bias := strings.Split(one_line, ":")
	// 	// 	ChannelMonitorValues_TX["TX6Bias"] = strings.TrimSpace(TX6Bias[1])
	// 	// 	continue
	// 	// }

	// 	if strings.Contains(one_line, "TX6Power") {
	// 		TX6Power := strings.Split(one_line, ":")
	// 		ChannelMonitorValues_TX[TX6POWER] = strings.TrimSpace(TX6Power[1])
	// 		continue
	// 	}

	// 	// if strings.Contains(one_line, "TX7Bias") {
	// 	// 	TX7Bias := strings.Split(one_line, ":")
	// 	// 	ChannelMonitorValues_TX["TX7Bias"] = strings.TrimSpace(TX7Bias[1])
	// 	// 	continue
	// 	// }

	// 	if strings.Contains(one_line, "TX7Power") {
	// 		TX7Power := strings.Split(one_line, ":")
	// 		ChannelMonitorValues_TX[TX7POWER] = strings.TrimSpace(TX7Power[1])
	// 		continue
	// 	}

	// 	// if strings.Contains(one_line, "TX8Bias") {
	// 	// 	TX8Bias := strings.Split(one_line, ":")
	// 	// 	ChannelMonitorValues_TX["TX8Bias"] = strings.TrimSpace(TX8Bias[1])
	// 	// 	continue
	// 	// }

	// 	if strings.Contains(one_line, "TX8Power") {
	// 		TX8Power := strings.Split(one_line, ":")
	// 		ChannelMonitorValues_TX[TX8POWER] = strings.TrimSpace(TX8Power[1])
	// 		continue
	// 	}

	// 	if strings.Contains(one_line, "RxPowerHighAlarm") {
	// 		RxPowerHighAlarm := strings.Split(one_line, ":")
	// 		Alarm_threshold_ChannelThresholdValues[RXPOWERHIGHALARM] = strings.TrimSpace(RxPowerHighAlarm[1])
	// 		continue
	// 	}

	// 	if strings.Contains(one_line, "RxPowerHighWarning") {
	// 		RxPowerHighWarning := strings.Split(one_line, ":")
	// 		Alarm_threshold_ChannelThresholdValues[RXPOWERHIGHWARNING] = strings.TrimSpace(RxPowerHighWarning[1])
	// 		continue
	// 	}

	// 	if strings.Contains(one_line, "RxPowerLowAlarm") {
	// 		RxPowerLowAlarm := strings.Split(one_line, ":")
	// 		Alarm_threshold_ChannelThresholdValues[RXPOWERLOWALARM] = strings.TrimSpace(RxPowerLowAlarm[1])
	// 		continue
	// 	}

	// 	if strings.Contains(one_line, "RxPowerLowWarning") {
	// 		RxPowerLowWarning := strings.Split(one_line, ":")
	// 		Alarm_threshold_ChannelThresholdValues[RXPOWERLOWWARNING] = strings.TrimSpace(RxPowerLowWarning[1])
	// 		continue
	// 	}

	// 	if strings.Contains(one_line, "TxBiasHighAlarm") {
	// 		TxBiasHighAlarm := strings.Split(one_line, ":")
	// 		Alarm_threshold_ChannelThresholdValues[TXBIASHIGHALARM] = strings.TrimSpace(TxBiasHighAlarm[1])
	// 		continue
	// 	}

	// 	if strings.Contains(one_line, "TxBiasHighWarning") {
	// 		TxBiasHighWarning := strings.Split(one_line, ":")
	// 		Alarm_threshold_ChannelThresholdValues[TXBIASHIGHWARNING] = strings.TrimSpace(TxBiasHighWarning[1])
	// 		continue
	// 	}

	// 	if strings.Contains(one_line, "TxBiasLowAlarm") {
	// 		TxBiasLowAlarm := strings.Split(one_line, ":")
	// 		Alarm_threshold_ChannelThresholdValues[TXBIASLOWALARM] = strings.TrimSpace(TxBiasLowAlarm[1])
	// 		continue
	// 	}

	// 	if strings.Contains(one_line, "TxBiasLowWarning") {
	// 		TxBiasLowWarning := strings.Split(one_line, ":")
	// 		Alarm_threshold_ChannelThresholdValues[TXBIASLOWWARNING] = strings.TrimSpace(TxBiasLowWarning[1])
	// 		continue
	// 	}

	// 	if strings.Contains(one_line, "TxPowerHighAlarm") {
	// 		TxPowerHighAlarm := strings.Split(one_line, ":")
	// 		Alarm_threshold_ChannelThresholdValues[TXPOWERHIGHALARM] = strings.TrimSpace(TxPowerHighAlarm[1])
	// 		continue
	// 	}

	// 	if strings.Contains(one_line, "TxPowerHighWarning") {
	// 		TxPowerHighWarning := strings.Split(one_line, ":")
	// 		Alarm_threshold_ChannelThresholdValues[TXPOWERHIGHWARNING] = strings.TrimSpace(TxPowerHighWarning[1])
	// 		continue
	// 	}

	// 	if strings.Contains(one_line, "TxPowerLowAlarm") {
	// 		TxPowerLowAlarm := strings.Split(one_line, ":")
	// 		Alarm_threshold_ChannelThresholdValues[TXPOWERLOWALARM] = strings.TrimSpace(TxPowerLowAlarm[1])
	// 		continue
	// 	}

	// 	if strings.Contains(one_line, "TxPowerLowWarning") {
	// 		TxPowerLowWarning := strings.Split(one_line, ":")
	// 		Alarm_threshold_ChannelThresholdValues[TXPOWERLOWWARNING] = strings.TrimSpace(TxPowerLowWarning[1])
	// 		continue
	// 	}

	// 	if strings.Contains(one_line, "TempHighAlarm") {
	// 		TempHighAlarm := strings.Split(one_line, ":")
	// 		Alarm_threshold_ModuleThresholdValues[TEMPHIGHALARM] = strings.TrimSpace(TempHighAlarm[1])
	// 		continue
	// 	}

	// 	if strings.Contains(one_line, "TempHighWarning") {
	// 		TempHighWarning := strings.Split(one_line, ":")
	// 		Alarm_threshold_ModuleThresholdValues[TEMPHIGHWARNING] = strings.TrimSpace(TempHighWarning[1])
	// 		continue
	// 	}

	// 	if strings.Contains(one_line, "TempLowAlarm") {
	// 		TempLowAlarm := strings.Split(one_line, ":")
	// 		Alarm_threshold_ModuleThresholdValues[TEMPLOWALARM] = strings.TrimSpace(TempLowAlarm[1])
	// 		continue
	// 	}

	// 	if strings.Contains(one_line, "TempLowWarning") {
	// 		TempLowWarning := strings.Split(one_line, ":")
	// 		Alarm_threshold_ModuleThresholdValues[TEMPLOWWARNING] = strings.TrimSpace(TempLowWarning[1])
	// 		continue
	// 	}

	// 	if strings.Contains(one_line, "VccHighAlarm") {
	// 		VccHighAlarm := strings.Split(one_line, ":")
	// 		Alarm_threshold_ModuleThresholdValues[VCCHIGHALARM] = strings.TrimSpace(VccHighAlarm[1])
	// 		continue
	// 	}

	// 	if strings.Contains(one_line, "VccHighWarning") {
	// 		VccHighWarning := strings.Split(one_line, ":")
	// 		Alarm_threshold_ModuleThresholdValues[VCCHIGHWARNING] = strings.TrimSpace(VccHighWarning[1])
	// 		continue
	// 	}

	// 	if strings.Contains(one_line, "VccLowAlarm") {
	// 		VccLowAlarm := strings.Split(one_line, ":")
	// 		Alarm_threshold_ModuleThresholdValues[VCCLOWALARM] = strings.TrimSpace(VccLowAlarm[1])
	// 		continue
	// 	}

	// }
}

func PortInfoMonitor_trap(server_ip string) {

	var pubsub *redis.PubSub
	var sKey, sVariable, sPsubString_APP, sPsubString_CFG string
	var DBNum int32
	dbclient := cmldbinfo.cmldbclient[CmlDbNo[CFG_DB]]

	sPsubString_APP = "__keyspace@" + strconv.Itoa(CmlDbNo[APP_DB]) + "__:" + PORT_STATUE_KEY + "*"
	sPsubString_CFG = "__keyspace@" + strconv.Itoa(CmlDbNo[CFG_DB]) + "__:" + SNMP_TRAP_SERVER_IP_PORT + "*"

	pubsub = dbclient.PSubscribe(sPsubString_APP, sPsubString_CFG)

	_, err := pubsub.Receive()
	defer pubsub.Close()
	if nil != err {
		pubsub.Close()
	}

	ch := pubsub.Channel()

	for msg := range ch {
		sVariable = msg.Channel

		if sVariable == "" || len(sVariable) <= len("__keyspace@6__:") {
			fmt.Println("Unkown information!")
			continue
		}

		sKey = sVariable[len("__keyspace@4__:"):]
		switch sVariable[0:len("__keyspace@4__:")] {
		case "__keyspace@0__:":
			dbclient = cmldbinfo.cmldbclient[CmlDbNo[APP_DB]]
			DBNum = 0
			snmpTrapMsgToServer(dbclient, sKey, msg.Payload, DBNum)

		case "__keyspace@4__:":
			dbclient = cmldbinfo.cmldbclient[CmlDbNo[CFG_DB]]
			DBNum = 4
			println("msg.Payload", msg.Payload)
			cfg_server_ip(dbclient, sKey, msg.Payload, DBNum)
		default:
			continue
		}

	}

}

func removeElement(slice []string, element string) []string {
	for i := 0; i < len(slice); i++ {
		if slice[i] == element {
			// 找到要删除的元素，使用切片操作移除该元素
			slice = append(slice[:i], slice[i+1:]...)
			break
		}
	}
	return slice
}

func cfg_server_ip(dbclient *redis.Client, sKey string, sOperation string, dbNum int32) {
	println("dbclient.Type(sKey).Val():", dbclient.Type(sKey).Val())
	switch dbclient.Type(sKey).Val() {
	case "hash":

		if strings.Contains(sOperation, "del") {
			println("len sOperation:", len(sOperation))
			ip := strings.Split(sKey, "|")

			removeElement(serverip, ip[1])
			println("remove ip:", ip[1])
		} else {
			infoStruct := dbclient.HGet(sKey, SERVER_IP_PORT).Val()

			for _, tmp := range serverip {
				if tmp == infoStruct {
					return
				}
			}
			println("set server ip:", infoStruct)
			serverip = append(serverip, infoStruct)
		}

	case "none":
		if strings.Contains(sOperation, "del") {
			println("len sOperation:", len(sOperation))
			ip := strings.Split(sKey, "|")

			removeElement(serverip, ip[1])
			println("remove ip:", ip[1])
		} else {
			infoStruct := dbclient.HGet(sKey, SERVER_IP_PORT).Val()
			for _, tmp := range serverip {
				if tmp == infoStruct {
					return
				}
			}
			println("set server ip:", infoStruct)
			serverip = append(serverip, infoStruct)
		}
	}
}

func snmpTrapMsgToServer(dbclient *redis.Client, sKey string, sOperation string, dbNum int32) {
	var now_status string
	switch dbclient.Type(sKey).Val() {
	case "hash":
		infoStruct := dbclient.HGetAll(sKey).Val()
		intf := strings.Split(sKey, ":")

		if infoStruct[ADMIN_STATUS] == "up" && infoStruct[OPER_STATUS] == "up" {
			now_status = "up"
		} else {
			now_status = "down"
		}

		if intf_status_global[intf[1]] != now_status {
			intf_status_global[intf[1]] = now_status
			collateSendSnmpTrapMessages(dbclient, intf[1], infoStruct[ADMIN_STATUS], infoStruct[OPER_STATUS])
		}

	default:
		return

	}
}

func collateSendSnmpTrapMessages(dbclient *redis.Client, intf string, admin_status string, oper_status string) {
	println(intf, "status change admin_status ", admin_status, " oper_status ", oper_status)
	var ticknum uint32
	//var ifIndex int32
	currentTime := time.Now()
	year, month, day := currentTime.Date()
	hour, min, sec := currentTime.Clock()
	mode := make(map[string]string)
	ChannelMonitorValues_RX := make(map[string]string)
	ChannelMonitorValues_TX := make(map[string]string)
	Alarm_threshold_ChannelThresholdValues := make(map[string]string)
	Alarm_threshold_ModuleThresholdValues := make(map[string]string)
	get_inportant_message(mode, ChannelMonitorValues_RX, ChannelMonitorValues_TX,
		Alarm_threshold_ChannelThresholdValues, Alarm_threshold_ModuleThresholdValues, intf)

	var varBinds snmpgo.VarBinds //VarBinds{*oid, value}
	varBinds = append(varBinds, snmpgo.NewVarBind(snmpgo.OidSysUpTime, snmpgo.NewTimeTicks(ticknum)))
	// println("1+++++++++++++++++++++++++++++++++++++++++")
	// println(snmpgo.NewTimeTicks(ticknum))
	oid, err := snmpgo.NewOid(SNMP_OID_STATUES)
	if err != nil {
		fmt.Println("Error creating Oid:", err)
		return
	}

	if admin_status != "up" || oper_status != "up" {
		varBinds = append(varBinds, snmpgo.NewVarBind(oid, snmpgo.NewOctetString([]byte("down")))) //linkdown oid
	} else {
		varBinds = append(varBinds, snmpgo.NewVarBind(oid, snmpgo.NewOctetString([]byte("up")))) //linkup oid
	}

	// println("2+++++++++++++++++++++++++++++++++++++++++")
	// println(varBinds)

	oid, _ = snmpgo.NewOid(SNMP_OID_SYSTIME)
	time_str := strconv.Itoa(year) + "." + strconv.Itoa(int(month)) + "." + strconv.Itoa(day) + "." + strconv.Itoa(hour) + "." +
		strconv.Itoa(min) + "." + strconv.Itoa(sec)
	varBinds = append(varBinds, snmpgo.NewVarBind(oid, snmpgo.NewOctetString([]byte(time_str))))
	// println("3+++++++++++++++++++++++++++++++++++++++++")
	// println(time_str)

	oid, _ = snmpgo.NewOid(SNMP_OID_INTERFACE_INDEX)
	varBinds = append(varBinds, snmpgo.NewVarBind(oid, snmpgo.NewInteger(intf_index_kernal[intf])))
	// println("4+++++++++++++++++++++++++++++++++++++++++")
	// println(time_str)
	oid, _ = snmpgo.NewOid(SNMP_OID_INTERFACE_NAME) //ifindex oid:1.3.6.1.2.1.2.2.1.1.index (integer)
	varBinds = append(varBinds, snmpgo.NewVarBind(oid, snmpgo.NewOctetString([]byte(intf))))
	// println("5+++++++++++++++++++++++++++++++++++++++++")
	// println(intf_index_kernal[intf])
	if admin_status == "up" {
		oid, _ = snmpgo.NewOid(SNMP_OID_ADMIN_STATUS) //ifindex oid:1.3.6.1.2.1.2.2.1.7.adminstatus (integer:1 up,2 down)
		varBinds = append(varBinds, snmpgo.NewVarBind(oid, snmpgo.NewOctetString([]byte("up"))))
	} else {
		oid, _ = snmpgo.NewOid(SNMP_OID_ADMIN_STATUS) //ifindex oid:1.3.6.1.2.1.2.2.1.7.adminstatus (integer:1 up,2 down)
		varBinds = append(varBinds, snmpgo.NewVarBind(oid, snmpgo.NewOctetString([]byte("down"))))
	}
	// println("6+++++++++++++++++++++++++++++++++++++++++")
	// println(intf_index_kernal[intf])
	if oper_status == "up" {
		oid, _ = snmpgo.NewOid(SNMP_OID_OPER_STATUS) //ifindex oid:1.3.6.1.2.1.2.2.1.7.operstatus (integer:)
		varBinds = append(varBinds, snmpgo.NewVarBind(oid, snmpgo.NewOctetString([]byte("up"))))
	} else {
		oid, _ = snmpgo.NewOid(SNMP_OID_OPER_STATUS) //ifindex oid:1.3.6.1.2.1.2.2.1.7.operstatus (integer:)
		varBinds = append(varBinds, snmpgo.NewVarBind(oid, snmpgo.NewOctetString([]byte("down"))))
	}
	// println("7+++++++++++++++++++++++++++++++++++++++++")
	// println(oper_status)
	// 模块厂商、模块PN、模块SN、模块温度。

	oid, _ = snmpgo.NewOid(SNMP_OID_MOD_MESSG)
	mod_str := mode[VENDOR_NAME] + "|" + mode[VENDOR_PN] + "|" + mode[VENDOR_SN] + "|" + mode[TEMPERATURE]
	varBinds = append(varBinds, snmpgo.NewVarBind(oid, snmpgo.NewOctetString([]byte(mod_str))))
	// println("8+++++++++++++++++++++++++++++++++++++++++")
	// println(mod_str)
	//模块各个通道的接收功率:
	oid, _ = snmpgo.NewOid(SNMP_OID_ChannelMonitorValues_RX)
	ChannelMonitorValues_RX_STR := ChannelMonitorValues_RX[RX1POWER] + "|" + ChannelMonitorValues_RX[RX2POWER] + "|" + ChannelMonitorValues_RX[RX3POWER] +
		"|" + ChannelMonitorValues_RX[RX4POWER] + "|" + ChannelMonitorValues_RX[RX5POWER] + "|" + ChannelMonitorValues_RX[RX6POWER] +
		"|" + ChannelMonitorValues_RX[RX7POWER] + "|" + ChannelMonitorValues_RX[RX8POWER]

	varBinds = append(varBinds, snmpgo.NewVarBind(oid, snmpgo.NewOctetString([]byte(ChannelMonitorValues_RX_STR))))
	// println("9+++++++++++++++++++++++++++++++++++++++++")
	// println(ChannelMonitorValues_RX_STR)
	// 模块各个通道的发送功率:
	oid, _ = snmpgo.NewOid(SNMP_OID_ChannelMonitorValues_TX)
	ChannelMonitorValues_TX_STR := ChannelMonitorValues_TX[TX1POWER] + "|" + ChannelMonitorValues_TX[TX2POWER] + "|" + ChannelMonitorValues_TX[TX3POWER] +
		"|" + ChannelMonitorValues_TX[TX4POWER] + "|" + ChannelMonitorValues_TX[TX5POWER] + "|" + ChannelMonitorValues_TX[TX6POWER] +
		"|" + ChannelMonitorValues_TX[TX7POWER] + "|" + ChannelMonitorValues_TX[TX8POWER]
	varBinds = append(varBinds, snmpgo.NewVarBind(oid, snmpgo.NewOctetString([]byte(ChannelMonitorValues_TX_STR))))
	// println("10+++++++++++++++++++++++++++++++++++++++++")
	// println(ChannelMonitorValues_TX_STR)
	// 告警阈值 ChannelThresholdValues
	oid, _ = snmpgo.NewOid(SNMP_OID_Alarm_threshold_ChannelThresholdValues)
	Alarm_threshold_ChannelThresholdValues_STR := Alarm_threshold_ChannelThresholdValues[RXPOWERHIGHALARM] + "|" +
		Alarm_threshold_ChannelThresholdValues[RXPOWERHIGHWARNING] + "|" +
		Alarm_threshold_ChannelThresholdValues[RXPOWERLOWALARM] + "|" +
		Alarm_threshold_ChannelThresholdValues[RXPOWERLOWWARNING] + "|" +
		Alarm_threshold_ChannelThresholdValues[TXBIASHIGHALARM] + "|" +
		Alarm_threshold_ChannelThresholdValues[TXBIASHIGHWARNING] + "|" +
		Alarm_threshold_ChannelThresholdValues[TXBIASLOWALARM] + "|" +
		Alarm_threshold_ChannelThresholdValues[TXBIASLOWWARNING] + "|" +
		Alarm_threshold_ChannelThresholdValues[TXPOWERHIGHALARM] + "|" +
		Alarm_threshold_ChannelThresholdValues[TXPOWERHIGHWARNING] + "|" +
		Alarm_threshold_ChannelThresholdValues[TXPOWERLOWALARM] + "|" +
		Alarm_threshold_ChannelThresholdValues[TXPOWERLOWWARNING]

	varBinds = append(varBinds, snmpgo.NewVarBind(oid, snmpgo.NewOctetString([]byte(Alarm_threshold_ChannelThresholdValues_STR))))
	// println("11+++++++++++++++++++++++++++++++++++++++++")
	// println(Alarm_threshold_ChannelThresholdValues_STR)
	// 告警阈值 ModuleThresholdValues
	oid, _ = snmpgo.NewOid(SNMP_OID_Alarm_threshold_ModuleThresholdValues)
	Alarm_threshold_ModuleThresholdValues_STR := Alarm_threshold_ModuleThresholdValues[TEMPHIGHALARM] + "|" +
		Alarm_threshold_ModuleThresholdValues[TEMPHIGHWARNING] + "|" +
		Alarm_threshold_ModuleThresholdValues[TEMPLOWALARM] + "|" +
		Alarm_threshold_ModuleThresholdValues[TEMPLOWWARNING] + "|" +
		Alarm_threshold_ModuleThresholdValues[VCCHIGHALARM] + "|" +
		Alarm_threshold_ModuleThresholdValues[VCCHIGHWARNING] + "|" +
		Alarm_threshold_ModuleThresholdValues[VCCLOWALARM] + "|" +
		Alarm_threshold_ModuleThresholdValues[VCCLOWWARNING]

	varBinds = append(varBinds, snmpgo.NewVarBind(oid, snmpgo.NewOctetString([]byte(Alarm_threshold_ModuleThresholdValues_STR))))
	// println("12+++++++++++++++++++++++++++++++++++++++++")
	// println(Alarm_threshold_ModuleThresholdValues_STR)

	//发送
	for _, ip := range serverip {
		println("will trap ip:", ip)
		snmp, err := snmpgo.NewSNMP(snmpgo.SNMPArguments{
			Version:   snmpgo.V2c,
			Address:   ip, /*"192.168.50.1:162"*/
			Retries:   1,
			Community: community,
		})

		if err != nil {
			// Failed to create snmpgo.SNMP object
			fmt.Println(err)
			continue
		}
		if err = snmp.Open(); err != nil {
			// Failed to open connection
			fmt.Println(err)
			continue
		}
		defer snmp.Close()

		if err = snmp.V2Trap(varBinds); err != nil {
			// Failed to request
			fmt.Println(err)
			continue
		}
		println("tarp to:", ip)

	}

}

// func collateSendSnmpTrapMessages(dbclient *redis.Client, intf string, admin_status string,oper_status string ,sverstr string) {
// 	var ticknum uint32
// 	var ifIndex int32
// 	println("enter collateSendSnmpTrapMessages")
// 	sverstr += ":" + trap_port
// 	println("sverstr:",sverstr)
// 	snmp, err := snmpgo.NewSNMP(snmpgo.SNMPArguments{
// 		Version:   snmpgo.V2c,
// 		Address:   sverstr, /*"192.168.50.1:162"*/
// 		Retries:   1,
// 		Community: community,
// 	})
// 	if err != nil {
// 		// Failed to create snmpgo.SNMP object
// 		fmt.Println(err)
// 		return
// 	}

// 	var varBinds snmpgo.VarBinds //VarBinds{*oid, value}
// 	varBinds = append(varBinds, snmpgo.NewVarBind(snmpgo.OidSysUpTime, snmpgo.NewTimeTicks(ticknum)))

// 	oid, _ := snmpgo.NewOid("1.3.6.1.6.3.1.1.5.4") //linkup oid

// 	if admin_status != "up" || oper_status != "up" {
// 		oid, _ = snmpgo.NewOid("1.3.6.1.6.3.1.1.5.3") //linkdown oid
// 	}
// 	varBinds = append(varBinds, snmpgo.NewVarBind(snmpgo.OidSnmpTrap, oid))
// 	ifIndex = intf_index_kernal[intf]

// 	oid, _ = snmpgo.NewOid("1.3.6.1.2.1.2.2.1.1") //ifindex oid:1.3.6.1.2.1.2.2.1.1.index (integer)
// 	varBinds = append(varBinds, snmpgo.NewVarBind(oid, snmpgo.NewInteger(ifIndex)))

// 	if admin_status == "up" {
// 		oid, _ = snmpgo.NewOid("1.3.6.1.2.1.2.2.1.7")  //ifindex oid:1.3.6.1.2.1.2.2.1.7.adminstatus (integer:1 up,2 down)
// 		varBinds = append(varBinds, snmpgo.NewVarBind(oid, snmpgo.NewInteger(1)))
// 	}else{
// 		oid, _ = snmpgo.NewOid("1.3.6.1.2.1.2.2.1.7")  //ifindex oid:1.3.6.1.2.1.2.2.1.7.adminstatus (integer:1 up,2 down)
// 		varBinds = append(varBinds, snmpgo.NewVarBind(oid, snmpgo.NewInteger(2)))
// 	}

// 	if oper_status == "up" {
// 		oid, _ = snmpgo.NewOid("1.3.6.1.2.1.2.2.1.8")  //ifindex oid:1.3.6.1.2.1.2.2.1.7.operstatus (integer:)
// 	    varBinds = append(varBinds, snmpgo.NewVarBind(oid, snmpgo.NewInteger(1)))
// 	}else {
// 		oid, _ = snmpgo.NewOid("1.3.6.1.2.1.2.2.1.8")  //ifindex oid:1.3.6.1.2.1.2.2.1.7.operstatus (integer:)
// 	    varBinds = append(varBinds, snmpgo.NewVarBind(oid, snmpgo.NewInteger(2)))
// 	}

// 	if err = snmp.Open(); err != nil {
// 		// Failed to open connection
// 		fmt.Println(err)
// 		return
// 	}
// 	defer snmp.Close()

// 	if err = snmp.V2Trap(varBinds); err != nil {
// 		// Failed to request
// 		fmt.Println(err)
// 		return
// 	}
// 	println("trance ok")

// }
