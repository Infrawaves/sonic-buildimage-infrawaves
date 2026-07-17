#!/bin/bash

cwd=$(dirname $(readlink -f $0))
cd $cwd

CFLAGS=""
NIC_OFF=0x100000
QUEUES_PEER_FUN=8
FPGA=1
PV=1

#FT_2000_FLAGS=" -DRNPM_PKT_TIMEOUT=300 -DRNPM_RX_PKT_POLL_BUDGET=128 -DRNPM_PKT_TIMEOUT_TX=200  -DFT_PADDING"
FT_FLAGS=" -DRNPM_PKT_TIMEOUT=300 -DRNPM_RX_PKT_POLL_BUDGET=128 -DRNPM_PKT_TIMEOUT_TX=200 -DFT_PADDING "
BRIDGE_FLAGS=" -DTSRN10_RX_DEFAULT_LINE=2 -DTSRN10_RX_DEFAULT_BURST=2 "
#-DRNPM_DEFAULT_RINGS_CNT=4

Usage=" $0  [help] [hi_dma]  \n \
    [rx-debug] [tx-debug] [hw_debug] [debug] [skbdump] [io] \n \
    [pv=xx] [offloading]   \n \
    [poll] [no-tx-irq] [no-rx-irq] [irq-debug] \n \
    [queue=N] [nic=0xN]  \n \
    [no-pf0] [no-pf1] [2pf] [bar4]\
    [other-args] [no-pf1] [no-dma2] \n \
    [nombx] [mbox] [iov] [vf-debug] [ft] [ncsi] [no-msi] \n\
    <target> \n \


target: \n\tuv440-2pf-4port | uv440-2pf-2port | uv440-2pf-1port | pxe_0609 | n10"

is_ft_2000N=$(lscpu |grep FT-200 |wc -l)
if [ ${is_ft_2000N} -gt 0 ];then
    CFLAGS+=${FT_FLAGS}
fi

is_ft_2000=$(cat /proc/cpuinfo |grep "FT-2000/" |wc -l)
if [ ${is_ft_2000} -gt 0 ];then
    CFLAGS+=${FT_FLAGS} -DRNPM_IRQ_CHECK_USEC=10000
fi

is_ft_2500=$(lscpu |grep 2500 |wc -l)
if [ ${is_ft_2500} -gt 0 ];then
    CFLAGS+=${FT_FLAGS}
fi

is_euler=$(cat /etc/os-release |grep openEuler | wc -l)
if [ ${is_euler} -gt 0 ];then
    CFLAGS+=" -DEULER_OS "

fi

#check bridges
bridges=("10b5:8748" "10b5:8764")
for bridge in ${bridges[@]}
do
        is_bridges=$(lspci -n | grep $bridge -m 1 |wc -l)
        if [ ${is_bridges} -gt 0 ];then
                CFLAGS+=${BRIDGE_FLAGS}
                break
        fi
done



for arg in "$@"
do
    shift
    [[ $arg == *help ]]              && echo -e "$Usage"                               && exit 0
    [[ $arg == -h ]]                 && echo "$Usage"                                  && exit 0
    [[ $arg == queue* ]]             && IN_QUEUES_PEER_FUN=${arg//queue=/}                && continue
    [[ $arg == nic* ]]               && NIC_OFF=${arg//nic=/}                          && continue
    [[ $arg == asic ]]               && FPGA=0                                          && continue
    [[ $arg == pv ]]                 && PV=${arg//pv=/ }                  && continue

    # remove debug/io/no-tx-irq args
    [[ $arg == irq-debug ]]          && CFLAGS+=" -DIRQ_DEBUG=1 "                            && continue
    [[ $arg == temp_mac ]]          && CFLAGS+=" -DTEMP_MAC_TEST=1 "                            && continue
    [[ $arg == debug ]]              && CFLAGS+=" -DDEBUG=1 "                            && continue
    [[ $arg == hw-debug ]]           && CFLAGS+=" -DHW_DEBUG=1 "                            && continue
    [[ $arg == io ]]                 && CFLAGS+=" -DIO_PRINT=1 "                         && continue
    [[ $arg == no-tx-irq ]]          && CFLAGS+=" -DDISABLE_TX_IRQ=1 "                   && continue
    [[ $arg == no-rx-irq ]]          && CFLAGS+=" -DDISABLE_RX_IRQ=1 "                   && continue
    [[ $arg == poll* ]]              && CFLAGS+=" -DDISABLE_TX_IRQ=1 -DDISABLE_RX_IRQ=1  " && continue
    [[ $arg == skbdump ]]            && CFLAGS+=" -DSKB_DUMP=1  "                        && continue
    [[ $arg == hi_dma ]]             && CFLAGS+=" -DENABLE_64BIT_DMA  "                       && continue
    [[ $arg == offload* ]]           && CFLAGS+=" -DHW_OFFLOADING  "                      && continue
    [[ $arg == tx-debug* ]]          && CFLAGS+=" -DCONFIG_RNPM_TX_DEBUG=1  "                        && continue
    [[ $arg == rx-debug* ]]          && CFLAGS+=" -DCONFIG_RNPM_RX_DEBUG=1  "                        && continue
    [[ $arg == vf-debug* ]]          && CFLAGS+=" -DCONFIG_RNPM_VF_DEBUG=1  "                        && continue
    [[ $arg == no-pf1 ]]             && CFLAGS+=" -DCONFIG_RNPM_DISABLE_PF1=1  "                        && continue
    [[ $arg == no-msi ]]             && CFLAGS+=" -DRNPM_DISABLE_IRQ=1  "                        && continue
    [[ $arg == no-dma2 ]]             && CFLAGS+=" -DCONFIG_RNPM_DISABLE_DMA2=1  "                        && continue
    [[ $arg == no-dma1 ]]             && CFLAGS+=" -DCONFIG_RNPM_DISABLE_DMA1=1  "                        && continue
    [[ $arg == ncsi ]]             && CFLAGS+=" -DRNPM_N10_NCSI_RAR_ENTRIES=4  "                        && continue
    [[ $arg == feiteng ]]             && CFLAGS+=" -DFEITENG  "                        && continue
    [[ $arg == no-pf0 ]]             && CFLAGS+=" -DCONFIG_RNPM_DISABLE_PF0=1  "                        && continue
    [[ $arg == 2pf ]]         && CFLAGS+=" -DHAS_2PF  "                        && continue
    [[ $arg == nombx ]]             && CFLAGS+=" -DNO_MBX_VERSION=1  "                        && continue
    [[ $arg == vf ]]         && CFLAGS+=" -DENABLE_VF  "                        && continue
    [[ $arg == mbox ]]      && CFLAGS+=" -DCONFIG_RNPM_MBX=1  "                        && continue
    [[ $arg == iov ]]      && CFLAGS+=" -DCONFIG_RNPM_IOV=1  "                        && continue
    [[ $arg == simulate_tx ]]      && CFLAGS+=" -DSIMULATE_TX  "                        && continue
    [[ $arg == vebug ]]      && CFLAGS+=" -DRNPM_IOV_VEB_BUG_NOT_FIXED=1  "                        && continue
    [[ $arg == fix_mac ]]      && CFLAGS+=" -DFIX_MAC_TEST=1  "                        && continue
    [[ $arg == msg_probe ]]      && CFLAGS+=" -DMSG_PROBE_ENABLE=1  "   && continue
    [[ $arg == msg_ifup ]]      && CFLAGS+=" -DMSG_IFUP_ENABLE=1  " && continue
    [[ $arg == msg_ifdown ]]      && CFLAGS+=" -DMSG_IFDOWN_ENABLE=1  " && continue
    [[ $arg == close_ptp ]]      && CFLAGS+=" -DNO_PTP=1  "                        && continue
    [[ $arg == kylin_os ]]      && CFLAGS+=" -DKYLIN_OS=1  "                        && continue
    [[ $arg == kylin_sm ]]      && CFLAGS+=" -DRNPM_OPTM_WITH_LPAGE  "                        && continue
    [[ $arg == dcb ]]		     && FEATURE[${#FEATURE[*]}]=RNPM_DCB_SUPPORT=y && continue
    [[ $arg == ft ]]		     && CFLAGS+=$FT_2000_FLAGS && continue

# save other-arg
    set -- "$@" "$arg"
    done
    set -- "$@"
    TARGET=${1:-n10mbx}
shift
ARGS="$@"


[[ $TARGET == uv440-2pf-1port ]] && NIC_OFF=0x0      && FPGA=1 && CFLAGS+=" -DUV440_2PF -DRNPM_MAX_VF_CNT=64 -DMODE_1_PORT"
[[ $TARGET == uv440-2pf-2port ]] && NIC_OFF=0x0      && FPGA=1 && CFLAGS+=" -DUV440_2PF -DRNPM_MAX_VF_CNT=64 -DMODE_2_PORT"
[[ $TARGET == uv440-2pf-4port ]] && NIC_OFF=0x0      && FPGA=1 && CFLAGS+=" -DUV440_2PF -DRNPM_MAX_VF_CNT=64 -DMODE_4_PORT"
[[ $TARGET == n10 ]] && NIC_OFF=0x0      &&  FPGA=1 && CFLAGS+=" -DNO_MBX_VERSION=1 -DTEMP_MAC_TEST -DN10 -DRNPM_MAX_VF_CNT=64"
[[ $TARGET == n10mbx ]] && NIC_OFF=0x0      &&  FPGA=0 && CFLAGS+=" -DN10M -DRNPM_FIX_MAC_PADDING "

if [[ -z "$IN_QUEUES_PEER_FUN" ]];then
IN_QUEUES_PEER_FUN=$QUEUES_PEER_FUN
fi

install -D -m 644 pci.ids /usr/share/hwdata/pci.ids.d/mucse.ids 2>/dev/null

buildargs=" $CMDLINE $ARGS $CFLAGS  "
if [ $FPGA -ne "0" ];then
    buildargs+=" -DCONFIG_RNPM_FPGA " 
fi
echo "build: $TARGET, $buildargs "

echo "EXTRA_CFLAGS += $buildargs " > .define.mk

make -C ../src clean
export SWD=$cwd
make -C ../src ${FEATURE[@]} -j3
