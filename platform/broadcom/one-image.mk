# sonic broadcom one image installer

SONIC_ONE_IMAGE = sonic-broadcom.bin
$(SONIC_ONE_IMAGE)_MACHINE = broadcom
$(SONIC_ONE_IMAGE)_DEPENDENT_MACHINE = broadcom-dnx
$(SONIC_ONE_IMAGE)_IMAGE_TYPE = onie
$(SONIC_ONE_IMAGE)_INSTALLS += $(PDDF_PLATFORM_MODULE)
$(SONIC_ONE_IMAGE)_INSTALLS += $(SYSTEMD_SONIC_GENERATOR)
$(SONIC_ONE_IMAGE)_INSTALLS += $(FLASHROM)
$(SONIC_ONE_IMAGE)_LAZY_INSTALLS += $(ACCTON_AS7712_32X_PLATFORM_MODULE) \
                               $(ACCTON_AS5712_54X_PLATFORM_MODULE) \
                               $(ACCTON_AS7816_64X_PLATFORM_MODULE) \
                               $(ACCTON_AS7716_32X_PLATFORM_MODULE) \
                               $(ACCTON_AS7312_54X_PLATFORM_MODULE) \
                               $(ACCTON_AS7326_56X_PLATFORM_MODULE) \
                               $(ACCTON_AS7716_32XB_PLATFORM_MODULE) \
                               $(ACCTON_AS6712_32X_PLATFORM_MODULE) \
                               $(ACCTON_AS7726_32X_PLATFORM_MODULE) \
                               $(ACCTON_AS4630_54PE_PLATFORM_MODULE) \
                               $(ACCTON_AS4630_54TE_PLATFORM_MODULE) \
                               $(ACCTON_MINIPACK_PLATFORM_MODULE) \
                               $(ACCTON_AS5812_54X_PLATFORM_MODULE) \
                               $(ACCTON_AS5812_54T_PLATFORM_MODULE) \
                               $(ACCTON_AS5835_54X_PLATFORM_MODULE) \
                               $(ACCTON_AS9716_32D_PLATFORM_MODULE) \
                               $(ACCTON_AS9726_32D_PLATFORM_MODULE) \
                               $(ACCTON_AS5835_54T_PLATFORM_MODULE) \
                               $(ACCTON_AS7312_54XS_PLATFORM_MODULE) \
                               $(ACCTON_AS7315_27XB_PLATFORM_MODULE) \
                               $(BRCM_XLR_GTS_PLATFORM_MODULE)
$(SONIC_ONE_IMAGE)_LAZY_BUILD_INSTALLS = $(BRCM_OPENNSL_KERNEL) $(BRCM_DNX_OPENNSL_KERNEL)
ifeq ($(INSTALL_DEBUG_TOOLS),y)
$(SONIC_ONE_IMAGE)_DOCKERS += $(SONIC_INSTALL_DOCKER_DBG_IMAGES)
$(SONIC_ONE_IMAGE)_DOCKERS += $(filter-out $(patsubst %-$(DBG_IMAGE_MARK).gz,%.gz, $(SONIC_INSTALL_DOCKER_DBG_IMAGES)), $(SONIC_INSTALL_DOCKER_IMAGES))
else
$(SONIC_ONE_IMAGE)_DOCKERS = $(SONIC_INSTALL_DOCKER_IMAGES)
endif

SONIC_INSTALLERS += $(SONIC_ONE_IMAGE)
