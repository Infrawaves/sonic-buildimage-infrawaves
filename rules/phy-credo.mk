PHY_CREDO = phy-credo_1.0_amd64.deb
#$(PHY_CREDO)_URL = "https://github.com/aristanetworks/sonic-firmware/raw/446f30ccd8626f904d89d5798da7294948e090a6/phy/phy-credo_1.0_amd64.deb"
#SONIC_ONLINE_DEBS += $(PHY_CREDO)
LIBPHY_CREDO_URL_PREFIX = "files/build/local-deb"
$(PHY_CREDO)_PATH = $(LIBPHY_CREDO_URL_PREFIX)
SONIC_COPY_DEBS += $(PHY_CREDO)