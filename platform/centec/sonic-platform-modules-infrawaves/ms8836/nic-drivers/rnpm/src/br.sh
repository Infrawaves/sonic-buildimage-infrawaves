 brctl addbr br0
 brctl addif br0 eth3
 brctl addif br0 eth5
 ifconfig br0 up
 echo 1 > /proc/sys/net/ipv4/ip_forward
