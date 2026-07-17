
net.ifnames=0 biosdevname=0

# ethtool
============
## show driver info 
ethtool -i rnpm<x>

## no manage
nmcli dev set rnpm00 managed no
nmcli dev set rnpm10 managed no

## debugfs
mkdir /debugfs
mount -t debugfs none /debugfs
cd /debugfs/rnpm/rnpm010


## show driver private flags and theire states
ethtool --show-priv-flags rnpm<x>

## enable/disable driver private feature flag
ethtool --set-priv-flags rnpm<x>      

## Queries the stateless offload status
ethtool -k rnpm<x>                    

## set the offload status
ethtool -K rnpm<x> [rx on|off] [tx on|off]  
[sg on|off] [tso on|off] [lro on|off] 
[gro on|off] [gso on|off] [rxvlan on|off] 
[txvlan on|off] [ntuple on/off] [rxhash on/off] 
[rx-all on/off] [rx-fcs on/off]

## show channels (number of queues)
ethtool -l rnpm<x>

## set channels  (number of queues)
ethtool -L rnpm<x> [rx <N>] [tx <N>]

## obtains additional device statistics
ethtool -S rnpm<x>

## irq affinity
cat /proc/interrupts |grep rnpm10
echo fffe > /proc/irq/<N>/smp_affinity

## tx queue select mask
 method 1
    ethtool -L rnpm<x> tx <N>
    echo XX >  /sys/module/rnpm10/drivers/pci\:rnpm10/module/parameters/tx_queue_mask

    ie: 
        let queue-3 do-tx 
            echo $(( 1<<2 )) >  /sys/module/rnpm10/parameters/tx_queue_mask

        let queue-3 + queue-4  do-tx 
            echo $(( (1<<2) | (1<<3))) >  /sys/module/rnpm10/parameters/tx_queue_mask
  methd 2 by tc 
    tc qdisc add dev rnpm00 root handle 1: multiq
    tc filter add dev rnpm00 parent 1: protocol ip prio 1 u32  match ip dst 1.2.3.8 action skbedit queue_mapping 0

    tc filter show dev rnpm00
    tc filter del dev rnpm00
  work-method
    ./tools/install_drv.sh
    # can only set when nic is down
    ethtool -L rnpm00 tx 2 rx 2
    ./tools/ifconfig_rnpm0.sh
    iperf3 -c 1.2.3.8
    ethtool -S rnpm00

## VLAN
    LINK :https://developers.redhat.com/blog/2017/09/14/vlan-filter-support-on-bridge/
    1. open vlan offload
        sudo ethtool -K rnpm00 rxvlan on
        sudo ethtool -K rnpm00 txvlan on

    2. add vlan dev (this)
        ip link add link rnpm00 name rnpm00.3112 type vlan id 3112
        ifconfig rnpm00.3112 192.168.30.100 netmask 255.255.255.0  up

    3. add vlan dev (peer)
        ip link add link p4p1 name p4p1.3112 type vlan id 3112
        ifconfig p4p1.3112 192.168.30.101 netmask 255.255.255.0 up

    4. test (this)
        ping 192.168.30.101

### VLAN active vid in vfs
    cat /sys/class/net/rnpmvf00/active_vid
    echo "vid" >> /sys/class/net/rnpmvf00/active_vid

### VLAN Filter
    1. ethtool -K rnpm00 rx-vlan-filter off


## VXLAN (ndo_udp_tunnel_add)
    ethtool -K rnpm00 tx-udp_tnl-segmentation

    # Enable inner packet checksums offload
    ethtool -K rnpm00 tx-udp_tnl-csum-segmentation on

    ip link add vxlan0 type vxlan \
        id 42 \
        dstport 4789 \
        remote 1.2.3.8 \
        local 1.2.3.3 \
        dev rnpm00

    ip -d link show vxlan0
    

## ntuple
    ethtool -K rnpm00 ntuple on

    ## sip,dip to queue 4
        ethtool --config-ntuple flow-type tcp4 \
         src-ip 10.23.4.6 dst-ip 10.23.4.18 action 3

    ## dport=80 to queue2
       ethtool -U rnpm00 flow-type tcp4 dst-port 80 action 2 

    ## ethtool --show-ntuple

## RSS
    ethtool -x rnpm00
    ethtool -X rnpm00 wight 6 2
    ethtool -n eth0 rx-flow-hash udp4
    ethtool -N eth0 rx-flow-hash udp4 sdfn

    ethtool -N eth0 flow-type ether dst 00:00:00:00:01:00 \
        m ff:ff:ff:ff:ff:ff src 00:00:00:00:20:00 m 00:00:00:00:00:00 \
        vlan 10 user-def 0x800000000 action 1 loc 5

## queue
    #set queue size
    ethtool -G rnpm00 rx 500 tx 400

    #get current queue size
    ethtool -g

## TSO
    ethtool -K rnpm00 tso on

## VF 

### VF vlan
    ip link set rnpm00 vf 1 vlan 32 qos 2

### VF mac-addr
    ip link set rnpm00 vf 1 mac 00:4e:31:30:44:80

    show ip link show rnpm00

### VF TX rate limit
     // set vf0 rate to 1000Mbps(peer queue)
     ip link set rnpm0 vf 1 rate 1000

## PUASE Frame
    ethtool -A rnpm00 rx on
    ethtool -A rnpm00 tx on
# multicast
    ip maddr add  

    ie:
        server: (192.168.31.99)
         socat UDP4-RECVFROM:6666,ip-add-membership=224.1.0.1:192.168.31.99,fork EXEC:"echo helloword"

        client(192.168.31.153):
            ip maddr add 
           echo aa | socat STDIO UDP4-DATAGRAM:224.1.0.1:6666,range=192.168.31.0/24

# macvlan
     ip link add macvlan1 link rnpm00 type macvlan mode bridge
     ip link add macvlan2 link rnpm00 type macvlan mode bridge
     ip netns add net1
     ip netns add net2
     ip link set macvlan1 netns net1
     ip link set macvlan2 netns net2


# vm hot-
    pci-detach vf from vm

