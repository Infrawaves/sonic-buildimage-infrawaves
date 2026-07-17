#!/bin/bash
echo “reset rpu”
./wr_bar2.sh 0x7030 0x2000000
./wr_bar2.sh 0x7030 0x2000200
echo "download iccm"
./downrpufirmware.sh program32.bin 0x200000
./downrpufirmware.sh program32.bin 0x280000
./downrpufirmware.sh program32.bin 0x300000
./downrpufirmware.sh program32.bin 0x380000
#sudo ./down 200000 ../../zhengxj/swe_gcc/swerv_rc_mpe_mac_iperf/program32.bin 
#sudo ./down 280000 ../../zhengxj/swe_gcc/swerv_rc_mpe_mac_iperf/program32.bin 
#sudo ./down 300000 ../../zhengxj/swe_gcc/swerv_rc_mpe_mac_iperf/program32.bin 
#sudo ./down 380000 ../../zhengxj/swe_gcc/swerv_rc_mpe_mac_iperf/program32.bin
echo "download dccm"
./downrpufirmware.sh data32_swe.bin 0x220000
./downrpufirmware.sh data32_swe.bin 0x2a0000
./downrpufirmware.sh data32_swe.bin 0x320000
./downrpufirmware.sh data32_swe.bin 0x3a0000
#sudo ./down 220000 ../../zhengxj/swe_gcc/swerv_rc_mpe_mac_iperf/data32_swe.bin
#sudo ./down 2a0000 ../../zhengxj/swe_gcc/swerv_rc_mpe_mac_iperf/data32_swe.bin
#sudo ./down 320000 ../../zhengxj/swe_gcc/swerv_rc_mpe_mac_iperf/data32_swe.bin
#sudo ./down 3a0000 ../../zhengxj/swe_gcc/swerv_rc_mpe_mac_iperf/data32_swe.bin
./w_bar0_reg.sh 0x198024 0x1
./w_bar0_reg.sh 0x198030 0x64
./w_bar0_reg.sh 0x198040 0x64
./w_bar0_reg.sh 0x198700 0xf
#sudo ./reg_write 0 0 198024 1
#sudo ./reg_write 0 0 198030 64
#sudo ./reg_write 0 0 198040 64
#sudo ./reg_write 0 0 198700 f
#sudo ethtool --set-priv-flags tsrn0 tx_to_rpu on
sudo ethtool --set-priv-flags enp1s0f0 to_rpu on
 ifconfig enp1s0f0 1.1.1.200/24 up
