package main

import (
	"bytes"
	"fmt"
	"os/exec"
	"strconv"
	"strings"

	"github.com/go-redis/redis"
)

func initIntfOidIndex() {
	intf_index_kernal = make(map[string]int32)
	var err error
	var cmdstr, out_ip_link_show_str string
	var out bytes.Buffer
	link_line := "link/"
	cmdstr = "ip link show"
	cmd := exec.Command("bash", "-c", cmdstr)
	cmd.Stdout = &out
	err = cmd.Run()
	if err != nil {
		fmt.Println("error:\n", err.Error())
	}
	out_ip_link_show_str = out.String()
	out_ip_link_show_str_attr := strings.Split(out_ip_link_show_str, "\n")
	for _, line := range out_ip_link_show_str_attr {
		if strings.Contains(line, link_line) {
			continue
		}
		index_line := strings.Split(line, ": ")
		if len(index_line) < 2 {
			continue
		}
		index_str, _ := strconv.ParseInt(strings.TrimSpace(index_line[0]), 10, 32) // base 10, 32 bits

		intf_index_kernal[strings.TrimSpace(index_line[1])] = int32(index_str)
	}

}

func InitCmlDbInfo() {

	cmldbinfo.cmldbclient[CmlDbNo[CFG_DB]] = redis.NewClient(&redis.Options{
		Addr:     "127.0.0.1:6379",
		Password: "",              // no password set
		DB:       CmlDbNo[CFG_DB], // state DB,
	})

	_, err := cmldbinfo.cmldbclient[CmlDbNo[CFG_DB]].Ping().Result()
	if err == nil {
		cmldbinfo.cmldbstate[CmlDbNo[CFG_DB]] = true
	}
	println("连接CFG_DB")

	cmldbinfo.cmldbclient[CmlDbNo[APP_DB]] = redis.NewClient(&redis.Options{
		Addr:     "127.0.0.1:6379",
		Password: "",              // no password set
		DB:       CmlDbNo[APP_DB], // state DB,
	})

	_, err = cmldbinfo.cmldbclient[CmlDbNo[APP_DB]].Ping().Result()
	if err == nil {
		cmldbinfo.cmldbstate[CmlDbNo[APP_DB]] = true
	}
	println("连接APP_DB")

	cmldbinfo.cmldbclient[CmlDbNo[STATE_DB]] = redis.NewClient(&redis.Options{
		Addr:     "127.0.0.1:6379",
		Password: "",                // no password set
		DB:       CmlDbNo[STATE_DB], // state DB,
	})

	_, err = cmldbinfo.cmldbclient[CmlDbNo[STATE_DB]].Ping().Result()
	if err == nil {
		cmldbinfo.cmldbstate[CmlDbNo[STATE_DB]] = true
	}
	println("连接STATE_DB")
}

func Initcommunity(communitystr string) {
	if len(community) == 0 {
		community = "public"
	} else {
		community = communitystr
	}
}

func Init_intf_status_global() {
	var dbclient *redis.Client
	intf_status_global = make(map[string]string)
	dbclient = cmldbinfo.cmldbclient[CmlDbNo[APP_DB]]

	keys, _ := dbclient.Keys(PORT_STATUE_KEY + "*").Result()

	for _, key := range keys {
		intf := strings.Split(key, ":")
		intfcfg := dbclient.HGetAll(key).Val()
		if intfcfg[ADMIN_STATUS] == "up" && intfcfg[OPER_STATUS] == "up" {
			intf_status_global[intf[1]] = "up"
		} else {
			intf_status_global[intf[1]] = "down"
		}
	}

	println("初始化后接口状态打印")

	for intf, status := range intf_status_global {
		println("intf:", intf, "status:", status)
	}

}

func Init_serverip_config() {
	serverip = make([]string, 0)
	dbclient := cmldbinfo.cmldbclient[CmlDbNo[CFG_DB]]
	keys, _ := dbclient.Keys(SNMP_TRAP_SERVER_IP_PORT + "*").Result()
	for _, key := range keys {
		ip := dbclient.HGet(key, SERVER_IP_PORT).Val()
		println("init serverip:", ip)
		serverip = append(serverip, ip)
	}

}
