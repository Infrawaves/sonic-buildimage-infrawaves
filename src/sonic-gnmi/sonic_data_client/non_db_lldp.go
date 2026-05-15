package client

import (
	"bytes"
	"encoding/json"
	"fmt"
	"os/exec"

	log "github.com/golang/glog"
)

const (
	SHOW_LLDP_NEIHBOR = "lldpcli -f json show neighbors"
)

/*get massage struct*/
type lldpOneNeighbor struct {
	Via     string                       `json:"via,omitempty"`
	Rid     string                       `json:"rid,omitempty"`
	Age     string                       `json:"age,omitempty"`
	Chassis map[string]lldpCliOneChassis `json:"chassis,omitempty"`
	Port    Port                         `json:"port,omitempty"`
}

type lldpCliOneChassis struct {
	Id         ID           `json:"id,omitempty"`
	Descr      string       `json:"descr,omitempty"`
	Ttl        string       `json:"ttl,omitempty"`
	Mgmt_ip    string       `json:"mgmt-ip,omitempty"`
	Capability []Capability `json:"capability,omitempty"`
}

type ID struct {
	Type  string `json:"type"`
	Value string `json:"value"`
}

type Capability struct {
	Type    string `json:"type"`
	Enabled bool   `json:"enabled"`
}

type Port struct {
	ID    ID     `json:"id,omitempty"`
	Descr string `json:"descr,omitempty"`
}

/*解析格式*/
type lldp_neighbors_msg struct {
	Data []one_intf_neihbor_msg `json:"data"`
	//Ethernet_sfp []ethernet_sfp `json:"ethernet_sfp"`
}

type one_intf_neihbor_msg struct {
	Lldp_rem_man_addr           string `json:"lldp_rem_man_addr"`
	Ldp_rem_sys_cap_supported   string `json:"lldp_rem_sys_cap_supported"`
	Lldp_rem_index              string `json:"lldp_rem_index"`
	Lldp_rem_sys_cap_enabled    string `json:"lldp_rem_sys_cap_enabled"`
	Lldp_loc_port_desc          string `json:"lldp_loc_port_desc"`
	Lldp_rem_chassis_id         string `json:"lldp_rem_chassis_id"`
	Lldp_rem_chassis_id_subtype string `json:"lldp_rem_chassis_id_subtype"`
	Lldp_rem_port_desc          string `json:"lldp_rem_port_desc"`
	Lldp_rem_port_id            string `json:"lldp_rem_port_id"`
	Lldp_rem_port_id_subtype    string `json:"lldp_rem_port_id_subtype"`
	Lldp_rem_sys_desc           string `json:"lldp_rem_sys_desc"`
	Lldp_rem_sys_name           string `json:"lldp_rem_sys_name"`
	Lldp_rem_time_mark          string `json:"lldp_rem_time_mark"`
}

func getLldpneighbors() ([]byte, error) {
	println("enter getLldpneighbors")
	var out bytes.Buffer

	var cmdstr, rtnstrtmp string

	cmdstr = SHOW_LLDP_NEIHBOR
	cmd := exec.Command("bash", "-c", cmdstr)
	cmd.Stdout = &out
	cmd.Run()

	rtnstrtmp = out.String()

	var json_ret []map[string]lldpOneNeighbor
	var json_list map[string]map[string][]map[string]lldpOneNeighbor

	json.Unmarshal([]byte(rtnstrtmp), &json_list)

	if _, ok := json_list["lldp"]; !ok {
		fmt.Printf("lldp node not exist\n")
		return nil, fmt.Errorf("lldp node not exist")
	}

	if _, ok := json_list["lldp"]["interface"]; !ok {
		fmt.Printf("interface sub node not exist\n")
		return nil, fmt.Errorf("interface sub node not exist")
	}

	if len(json_list["lldp"]["interface"]) != 0 {
		json_ret = json_list["lldp"]["interface"]
	} else {
		var json_one map[string]map[string]map[string]lldpOneNeighbor
		json.Unmarshal([]byte(rtnstrtmp), &json_one)
		if len(json_one["lldp"]["interface"]) != 0 {
			json_ret = append(json_ret, json_one["lldp"]["interface"])
		}
	}
	fmt.Printf("json_ret=%v\n", json_ret)
	lldpmsg := lldp_neighbors_msg{}
	for _, it := range json_ret { //多少邻居循环多少次
		intfceLldpMsg := one_intf_neihbor_msg{}
		for name, it1 := range it { //只循环一次
			for type_c, onechassis := range it1.Chassis {
				intfceLldpMsg.Lldp_rem_man_addr = onechassis.Mgmt_ip
				intfceLldpMsg.Lldp_rem_chassis_id = onechassis.Id.Value
				intfceLldpMsg.Lldp_rem_chassis_id_subtype = onechassis.Id.Type
				intfceLldpMsg.Lldp_rem_sys_desc = onechassis.Descr
				intfceLldpMsg.Lldp_rem_sys_name = type_c
				for _, capablity := range onechassis.Capability {

					if intfceLldpMsg.Ldp_rem_sys_cap_supported == "" {
						intfceLldpMsg.Ldp_rem_sys_cap_supported = capablity.Type
					} else {
						intfceLldpMsg.Ldp_rem_sys_cap_supported = intfceLldpMsg.Ldp_rem_sys_cap_supported + "," + capablity.Type
					}
					if capablity.Enabled == true {
						if intfceLldpMsg.Ldp_rem_sys_cap_supported == "" {
							intfceLldpMsg.Lldp_rem_sys_cap_enabled = capablity.Type
						} else {
							intfceLldpMsg.Lldp_rem_sys_cap_enabled = "," + capablity.Type
						}

					}
				}
			}

			intfceLldpMsg.Lldp_rem_index = it1.Rid
			intfceLldpMsg.Lldp_loc_port_desc = name
			intfceLldpMsg.Lldp_rem_port_desc = it1.Port.Descr
			intfceLldpMsg.Lldp_rem_port_id = it1.Port.ID.Value
			intfceLldpMsg.Lldp_rem_port_id_subtype = it1.Port.ID.Type
			intfceLldpMsg.Lldp_rem_time_mark = it1.Age

		}
		lldpmsg.Data = append(lldpmsg.Data, intfceLldpMsg)

	}

	b, err := json.Marshal(lldpmsg)
	if err != nil {
		log.V(2).Infof("%v", err)
		return b, err
	}
	return b, nil

}

