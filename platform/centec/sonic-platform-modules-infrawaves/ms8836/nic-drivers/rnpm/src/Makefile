# SPDX-License-Identifier: GPL-2.0
# Copyright(c) 2020 - 2025 Mucse Corporation.

ifneq ($(KERNELRELEASE),)
# kbuild part of makefile
#
# Makefile for the Mucse(R) 10GbE PCI Express Linux Network Driver
#
	EXTRA_CFLAGS += -I./include/ -I./ -I./base -DCONFIG_RNPM_FPGA -DRNPM_FIX_MAC_PADDING
#	EXTRA_CFLAGS += -Wno-unused-function -Wno-unused-variable -Wno-unused-label
	EXTRA_CFLAGS += -g -O3
	EXTRA_CFLAGS += $(CFLAGS)

	obj-m := rnpm.o
	rnpm-objs :=   \
		rnpm_common.o \
		rnpm_debugfs.o \
		rnpm_ethtool.o \
		rnpm_lib.o \
		rnpm_main.o \
		rnpm_mbx.o \
		rnpm_n10.o \
		rnpm_pcs.o \
		rnpm_mbx_fw.o\
		rnpm_phy.o \
		rnpm_sriov.o \
		rnpm_compat.o \
		rnpm_sysfs.o \
		rnpm_tc.o \
		rnpm_ptp.o \
		rnpm_mpe.o 

ifeq ($(RNPM_DCB_SUPPORT),y)
	rnpm-objs += rnpm_dcb.o
	EXTRA_CFLAGS += -DNET_FEATURE_DCB
endif


else	# ifneq($(KERNELRELEASE),)
# normal makefile

DRIVER := rnpm

ifeq (1,$(ipsec))
	EXTRA_CFLAGS += -DNET_FEATURE_IPSEC
endif

ifeq (,$(wildcard .define.mk))
	EXTRA_CFLAGS += -DN10M -DRNPM_FIX_MAC_PADDING
  #$(error Cannot find define.mk, run do_build.sh first)
else
        -include $(PWD)/.define.mk
	EXTRA_CFLAGS += -DN10M -DRNPM_FIX_MAC_PADDING
endif
	# EXTRA_CFLAGS += -Wno-unused-function -Wno-unused-variable -Wno-unused-label

ifeq (,$(wildcard common.mk))
  $(error Cannot find common.mk build rules)
else
  include common.mk
endif

# check for ft cpu ft2000
FT_FLAGS = $(shell lscpu | grep FT_200|wc -l)
ifneq ($(FT_FLAGS),0)
  EXTRA_CFLAGS += -DRNPM_PKT_TIMEOUT=300 -DRNPM_RX_PKT_POLL_BUDGET=128 -DRNPM_PKT_TIMEOUT_TX=200 -DFT_PADDING
  $(warning *** compile ft cpu 2000)
endif

FT_FLAGS = $(shell cat /proc/cpuinfo | grep "FT-2000/" |wc -l)
ifneq ($(FT_FLAGS),0)
  EXTRA_CFLAGS += -DRNPM_PKT_TIMEOUT=300 -DRNPM_RX_PKT_POLL_BUDGET=128 -DRNPM_PKT_TIMEOUT_TX=200 -DFT_PADDING -DRNPM_IRQ_CHECK_USEC=10000
endif

is_hexin = $(shell lscpu | grep ppc64le |wc -l)
ifneq ($(is_hexin),0)
    EXTRA_CFLAGS += -DRNP_MAX_RINGS=8
  	$(warning *** compile hexin cpu)
endif

#check for ft cpu 2500
FT_FLAGS = $(shell lscpu | grep 2500/|wc -l)
ifneq ($(FT_FLAGS),0)
  EXTRA_CFLAGS += -DRNPM_PKT_TIMEOUT=300 -DRNPM_RX_PKT_POLL_BUDGET=128 -DRNPM_PKT_TIMEOUT_TX=200 -DFT_PADDING
  $(warning *** compile ft cpu 2500)
endif
# check for bridges
PCI_BRIDGE = $(shell lspci -n | grep 10b5:8748 -m 1 |wc -l)
ifneq ($(PCI_BRIDGE),0)
  EXTRA_CFLAGS += -DTSRN10_RX_DEFAULT_LINE=2 -DTSRN10_RX_DEFAULT_BURST=2
  $(warning *** reduce desc fetch since spec pci bridge)
endif

PCI_BRIDGE = $(shell lspci -n | grep 10b5:8764 -m 1 |wc -l)
ifneq ($(PCI_BRIDGE),0)
  EXTRA_CFLAGS += -DTSRN10_RX_DEFAULT_LINE=2 -DTSRN10_RX_DEFAULT_BURST=2
  $(warning *** reduce desc fetch since spec pci bridge)
endif

# Check that kernel version is at least 2.6.0, since we don't support 2.4.x
# kernels with the rnpm driver. We can't use minimum_kver_check since SLES 10
# SP4's Make has a bug which causes $(eval) inside an ifeq conditional to error
# out. This was fixed in Make 3.81, but SLES 10 SP4 does not have a fix for
# this yet.
ifeq (0,$(shell [ ${KVER_CODE} -lt $(call get_kvercode,2,6,0) ]; echo "$?"))
  $(warning *** Aborting the build.)
  $(error This driver is not supported on kernel versions older than 2.6.0)
endif

######################
# Kernel Build Macro #
######################

# customized kernelbuild function
#
# ${1} is the kernel build target
# ${2} may contain extra rules to pass to kernelbuild macro
#
# We customize the kernelbuild target in order to provide our hack to disable
# CONFIG_PTP_1588_CLOCK support should -DNO_PTP_SUPPORT be defined in the extra
# cflags given on the command line.

devkernelbuild = $(call kernelbuild,$(if $(filter -DNO_PTP_SUPPORT,${EXTRA_CFLAGS}),CONFIG_PTP_1588_CLOCK=n) ${2},${1})

# Command to update initramfs or display a warning message
ifeq (${cmd_initrd},)
define cmd_initramfs
@echo "Unable to update initramfs. You may need to do this manually."
endef
else
define cmd_initramfs
@echo "Updating initramfs..."
-@$(call cmd_initrd)
endef
endif

###############
# Build rules #
###############

# Standard compilation, with regular output
The: 
	@+$(call devkernelbuild,modules)
     
# Standard compilation, with regular output
default:
	@+$(call devkernelbuild,modules)

# Noisy output, for extra debugging
noisy:
	@+$(call devkernelbuild,modules,V=1)

# Silence any output generated
silent:
	@+$(call devkernelbuild,modules,>/dev/null)

# Enable higher warning level
checkwarnings: clean
	@+$(call devkernelbuild,modules,W=1)

# Run sparse static analyzer
sparse: clean
	@+$(call devkernelbuild,modules,C=2 CF="-D__CHECK_ENDIAN__ -Wbitwise -Wcontext")

# Run coccicheck static analyzer
ccc: clean
	@+$(call devkernelbuild,modules,coccicheck MODE=report))

# Build manfiles
manfile:
	@gzip -c ../${DRIVER}.${MANSECTION} > ${DRIVER}.${MANSECTION}.gz

# Clean the module subdirectories
clean:
	@+$(call devkernelbuild,clean)
	@-rm -rf *.${MANSECTION}.gz *.ko .define.mk

# make for anolis os
anolis:  EXTRA_CFLAGS += -DANOLIS_OS
anolis:
	@echo "Compile for anolis .."
	@echo "EXTRA_CFLAGS += -DANOLIS_OS " > $(PWD)/.define.mk
	@+$(call devkernelbuild,modules)

# make for kylin os
kylin:  EXTRA_CFLAGS += -DKYLIN_OS
kylin:
	@echo "Compile for kylin..."
	@echo "EXTRA_CFLAGS += -DKYLIN_OS " > $(PWD)/.define.mk
	@+$(call devkernelbuild,modules)

# make for uos
uos:  EXTRA_CFLAGS += -DUOS_OS
uos:
	@echo "Compile for uos..."
	@echo "EXTRA_CFLAGS += -DUOS_OS " > $(PWD)/.define.mk
	@+$(call devkernelbuild,modules)

# make for ouler os
euler:  EXTRA_CFLAGS += -DEULER_OS
euler:
	@echo "Compile for euler..."
	@echo "EXTRA_CFLAGS += -DEULER_OS " > $(PWD)/.define.mk
	@+$(call devkernelbuild,modules)

# make for kylinsec os
kylinsec:  EXTRA_CFLAGS += -DKYLINSEC_OS
kylinsec:
	@echo "Compile for kylinsec os..."
	@echo "EXTRA_CFLAGS += -DKYLINSEC_OS " > $(PWD)/.define.mk
	@+$(call devkernelbuild,modules)

# make for kylin os with smaller memory
kylin_sm:  EXTRA_CFLAGS += -DKYLIN_OS -DRNPM_OPTM_WITH_LPAGE
kylin_sm:
	@echo "Compile for kylin with smaller memory..."
	@echo "EXTRA_CFLAGS += -DKYLIN_OS -DRNPM_OPTM_WITH_LPAGE " > $(PWD)/.define.mk
	@+$(call devkernelbuild,modules)

disable_split: EXTRA_CFLAGS += -DDISABLE_PACKET_SPLIT
disable_split:
	@echo "Compile with disable_split..."
	@echo "EXTRA_CFLAGS += -DDISABLE_PACKET_SPLIT " > $(PWD)/.define.mk
	@+$(call devkernelbuild,modules)

dma_slice: EXTRA_CFLAGS += -DRNPM_DMA_SLICE
dma_slice:
	@echo "Compile with dma slice..."
	@echo "EXTRA_CFLAGS += -DRNPM_DMA_SLICE " > $(PWD)/.define.mk
	@+$(call devkernelbuild,modules)
cmcc_ptp_extclok: EXTRA_CFLAGS += -DRNPM_CMCC_PTP_EXTCLOCK
cmcc_ptp_extclok:
	@echo "Compile with ptp use ext clock..."
	@echo "EXTRA_CFLAGS += -DRNPM_CMCC_PTP_EXTCLOCK " > $(PWD)/.define.mk
	@+$(call devkernelbuild,modules)
mac_ipc_off: EXTRA_CFLAGS += -DRNPM_WITH_IPC_OFF
mac_ipc_off:
	@echo "Compile with mac no ipc..."
	@echo "EXTRA_CFLAGS += -DRNPM_WITH_IPC_OFF " > $(PWD)/.define.mk
	@+$(call devkernelbuild,modules)

cache_align_128b: EXTRA_CFLAGS += -DRNPM_CACHE_ALIGN_128B
cache_align_128b:
	@echo "Compile with cache size 128..."
	@echo "EXTRA_CFLAGS += -DRNPM_CACHE_ALIGN_128B " > $(PWD)/.define.mk
	@+$(call devkernelbuild,modules)

pf1_one_port: EXTRA_CFLAGS += -DRNPM_PF1_ONE_PORT
pf1_one_port:
	@echo "Compile with only pf1 had one port..."
	@echo "EXTRA_CFLAGS += -DRNPM_PF1_ONE_PORT " > $(PWD)/.define.mk
	@+$(call devkernelbuild,modules)

fw_10g_1g_auto_det_on: EXTRA_CFLAGS += -DRNPM_FW_10G_1G_AUTO_DET_ON
fw_10g_1g_auto_det_on:
	@echo "Compile with enable fw 10g or 1g autodet..."
	@echo "EXTRA_CFLAGS += -DRNPM_FW_10G_1G_AUTO_DET_ON " > $(PWD)/.define.mk
	@+$(call devkernelbuild,modules)

pcie_repaire_off: EXTRA_CFLAGS += -DRNPM_DISABLE_REPAIRE
pcie_repaire_off:
	@echo "Compile with disable pcie repaire function..."
	@echo "EXTRA_CFLAGS += -DRNPM_DISABLE_REPAIRE " > $(PWD)/.define.mk
	@+$(call devkernelbuild,modules)

# Install the modules and manpage
mandocs_install: manfile
	@echo "Copying manpages..."
	@install -D -m 644 ${DRIVER}.${MANSECTION}.gz ${INSTALL_MOD_PATH}${MANDIR}/man${MANSECTION}/${DRIVER}.${MANSECTION}.gz

MODULE_FILE_PATH := /etc/modules-load.d/modules.conf

# Install kernel module files. This target is called by the RPM specfile
# when generating binary RPMs, and is not expected to modify files outside
# of the build root. Thus, it must not update initramfs, or run depmod.
modules_install: default
	@echo "Installing modules..."
	@install -D -m 644 ../pci.updates /usr/share/hwdata/pci.ids.d/mucse.ids 
ifneq ($(wildcard $(MODULE_FILE_PATH)),)
	@sed -e '/rnpm/d' /etc/modules-load.d/modules.conf > /etc/modules-load.d/modules.conf
	@echo rnpm >> /etc/modules-load.d/modules.conf
endif
	@+$(call devkernelbuild,modules_install)

# After installing all the files, perform necessary work to ensure the
# system will use the new modules. This includes running depmod to update
# module dependencies and updating the initramfs image in case the module is
# loaded during early boot.
install: modules_install mandocs_install
	@echo "Running depmod..."
	$(call cmd_depmod)
	$(call cmd_initramfs)

mandocs_uninstall:
	if [ -e ${INSTALL_MOD_PATH}${MANDIR}/man${MANSECTION}/${DRIVER}.${MANSECTION}.gz ] ; then \
		rm -f ${INSTALL_MOD_PATH}${MANDIR}/man${MANSECTION}/${DRIVER}.${MANSECTION}.gz ; \
	fi;

# Remove installed module files. This target is called by the RPM specfile
# when generating binary RPMs, and is not expected to modify files outside
# of the build root. Thus, it must not update the initramfs image or run
# depmod.
modules_uninstall:
ifneq ($(wildcard $(MODULE_FILE_PATH)),)
	@sed -e '/rnpm/d' /etc/modules-load.d/modules.conf > /etc/modules-load.d/modules.conf
endif
	rm -f ${INSTALL_MOD_PATH}/lib/modules/${KVER}/${INSTALL_MOD_DIR}/${DRIVER}.ko;

# After uninstalling all the files, perform necessary work to restore the
# system back to using the default kernel modules. This includes running
# depmod to update module dependencies and updating the initramfs image.
uninstall:
ifneq ($(wildcard $(MODULE_FILE_PATH)),)
	@sed -e '/rnpm/d' /etc/modules-load.d/modules.conf > /etc/modules-load.d/modules.conf
endif
	rm -f ${INSTALL_MOD_PATH}/lib/modules/${KVER}/${INSTALL_MOD_DIR}/${DRIVER}.ko;
	$(call cmd_depmod)
	$(call cmd_initramfs)

########
# Help #
########
help:
	@echo 'Build targets:'
	@echo '  default             - Build module(s) with standard verbosity'
	@echo '  noisy               - Build module(s) with V=1 verbosity -- very noisy'
	@echo '  silent              - Build module(s), squelching all output'
	@echo ''
	@echo 'Static Analysis:'
	@echo '  checkwarnings       - Clean, then build module(s) with W=1 warnings enabled'
	@echo '  sparse              - Clean, then check module(s) using sparse'
	@echo '  ccc                 - Clean, then check module(s) using coccicheck'
	@echo ''
	@echo 'Cleaning targets:'
	@echo '  clean               - Clean files generated by kernel module build'
	@echo ''
	@echo 'Other targets:'
	@echo '  manfile             - Generate a gzipped manpage'
	@echo '  modules_install     - Install the module(s) only'
	@echo '  mandocs_install     - Install the manpage only'
	@echo '  install             - Build then install the module(s) and manpage, and update initramfs'
	@echo '  modules_uninstall   - Uninstall the module(s) only'
	@echo '  mandocs_uninstall   - Uninstall the manpage only'
	@echo '  uninstall           - Uninstall the module(s) and manpage, and update initramfs'
	@echo '  anolis              - Compile module on anolis platform'
	@echo '  kylin               - Compile module on kylin platform'
	@echo '  kylin_sm            - Compile module on kylin platform, reduce memory usage (split 64kb page into multi for skb)'
	@echo '  disable_split       - Compile with packet split, reduce memory usage and use alloc skb for page'
	@echo '  dma_slice           - Compile with dma slice when pagesize is >= 64k'
	@echo '  cmcc_ptp_extclok    - Compile with cmcc custom ptp timestamp used ext clock'
	@echo '  uos                 - Compile module on uos platform'
	@echo '  euler               - Compile module on euler platform'
	@echo '  pf1_one_port        - Compile with only pf1 had one port'
	@echo '  mac_ipc_off         - Compile with mac with ipc off'
	@echo '  help                - Display this help message'
	@echo ''
	@echo 'Variables:'
	@echo '  LINUX_VERSION       - Debug tool to force kernel LINUX_VERSION_CODE. Use at your own risk.'
	@echo '  W=N                 - Kernel variable for setting warning levels'
	@echo '  V=N                 - Kernel variable for setting output verbosity'
	@echo '  INSTALL_MOD_PATH    - Add prefix for the module and manpage installation path'
	@echo '  INSTALL_MOD_DIR     - Use module directory other than updates/drivers/net/ethernet/intel/${DRIVER}'
	@echo ' Other variables may be available for tuning make process, see'
	@echo ' Kernel Kbuild documentation for more information'

.PHONY: default noisy clean manfile silent sparse ccc install uninstall help

endif	# ifneq($(KERNELRELEASE),)
