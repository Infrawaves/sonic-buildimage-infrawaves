package main

import (
	"github.com/go-redis/redis"
)

var CmlDbNo = map[string]int{
	"APP_DB":      0,
	"ASIC_DB":     1,
	"COUNTERS_DB": 2,
	"LOGLEVEL_DB": 3,
	"CONFIG_DB":   4,
	"PFC_WD_DB":   5,
	"STATE_DB":    6,
}

const (
	CFG_DB      = "CONFIG_DB"
	APP_DB      = "APP_DB"
	COUTER_DB   = "COUNTERS_DB"
	LOGLEVEL_DB = "LOGLEVEL_DB"
	ASIC_DB     = "ASIC_DB"
	STATE_DB    = "STATE_DB"
)

const (
	PORT_STATUE_KEY          = "PORT_TABLE:"
	SNMP_TRAP_SERVER_IP_PORT = "SNMP_TRAP_SERVER"

	SERVER_IP_PORT = "serverip_port"

	ADMIN_STATUS = "admin_status"
	OPER_STATUS  = "oper_status"
)

type T_CML_DBINFO struct {
	cmldbclient [8]*redis.Client
	cmldbstate  [8]bool
}

var cmldbinfo T_CML_DBINFO

var intf_status_global map[string]string
var intf_index_kernal map[string]int32
var community string

// var trap_port string
var serverip []string

func main() {
	var serverip string
	var communitystr string
	//var port string

	// flag.StringVar(&serverip, "serverip", "", "server ip")
	// flag.StringVar(&communitystr, "community", "", "community")
	// flag.StringVar(&port, "port", "", "port")
	// flag.Parse()
	// if serverip == "" || len(strings.Split(serverip, ".")) != 4 {
	// 	println("ip false")
	// 	return
	// }
	// if port == "" {
	// 	trap_port = "162"
	// 	println("port 162")
	// } else {
	// 	trap_port = port
	// }

	initIntfOidIndex()
	InitCmlDbInfo()
	Initcommunity(communitystr)
	Init_intf_status_global()
	Init_serverip_config()

	PortInfoMonitor_trap(serverip)

}
