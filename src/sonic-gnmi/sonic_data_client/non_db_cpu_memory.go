package client

import (
	"bytes"
	"encoding/json"
	"os/exec"
	"strings"

	log "github.com/golang/glog"
)

const (
	SHOW_CPU_MESSGE    = "mpstat -P ALL"
	SHOW_MEMORY_MESSGE = "free -h"
)

type one_cpu_msg struct {
	Name string `json:"Cpuname"`
	Usr  string `json:"usr"`
	Sys  string `json:"sys"`
}
type cpu_memory_mesg struct {
	Cpu_msg   []one_cpu_msg `json:"cpu_msg"`
	Mem_total string        `json:"mem_total"`
}

func getCpuMemory() ([]byte, error) {
	println("enter getCpuMemory")

	var out bytes.Buffer
	var cmdstr, rtnstrtmp string

	cmdstr = SHOW_CPU_MESSGE
	cmd := exec.Command("bash", "-c", cmdstr)
	cmd.Stdout = &out
	err := cmd.Run()
	rtnstrtmp = out.String()

	cpuMemoryMesg := cpu_memory_mesg{}
	if err == nil {
		allCpumesg_list := strings.Split(rtnstrtmp, "\n")
		if len(allCpumesg_list) >= 2 {
			for _, one_line := range allCpumesg_list[3:] {

				cpumsg := strings.Fields(one_line)
				if len(cpumsg) >= 6 {
					oneCpu := one_cpu_msg{}
					oneCpu.Name = cpumsg[2]
					oneCpu.Sys = cpumsg[5]
					oneCpu.Usr = cpumsg[3]
					cpuMemoryMesg.Cpu_msg = append(cpuMemoryMesg.Cpu_msg, oneCpu)
				}

			}
		} else {
			println("no cpu")
		}
	}

	cmdstr = SHOW_MEMORY_MESSGE
	cmd = exec.Command("bash", "-c", cmdstr)
	cmd.Stdout = &out
	cmd.Run()

	rtnstrtmp = out.String()

	meMorymsg_list := strings.Split(rtnstrtmp, "\n")
	if len(meMorymsg_list) >= 2 {
		for _, one_line := range meMorymsg_list[1:] {
			if strings.Contains(one_line, "Mem") {
				mmymsg := strings.Fields(one_line)
				cpuMemoryMesg.Mem_total = mmymsg[1]
			}

		}
	}
	b, err := json.Marshal(cpuMemoryMesg)
	if err != nil {
		log.V(2).Infof("%v", err)
		return b, err
	}
	return b, nil

}

