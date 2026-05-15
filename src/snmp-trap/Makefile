ifeq ($(GOPATH),)
export GOPATH=/tmp/go
endif
export PATH := $(PATH):$(GOPATH)/bin

INSTALL := /usr/bin/install
DBDIR := /var/run/redis/sonic-db/
GO ?= /usr/local/go/bin/go
TOP_DIR := $(abspath ..)
BUILD_DIR := build/bin
export GOBIN := $(abspath $(BUILD_DIR))
export PATH := $(PATH):$(GOBIN):$(shell dirname $(GO))

SRC_FILES=$(shell find . -name '*.go' | grep -v '_test.go' | grep -v '/tests/')

# GO_DEPS := vendor/.done

all: snmp-trap

go.mod:
	$(GO) mod init

# $(GO_DEPS): go.mod $(PATCHES) swsscommon_wrap
# 	#$(GO) mod vendor
# 	#$(GO) mod download golang.org/x/crypto@v0.0.0-20191206172530-e9b2fee46413
# 	#$(GO) mod download github.com/jipanyang/gnxi@v0.0.0-20181221084354-f0a90cca6fd0
# 	#cp -r $(GOPATH)/pkg/mod/golang.org/x/crypto@v0.0.0-20191206172530-e9b2fee46413/* vendor/golang.org/x/crypto/
# 	#cp -r $(GOPATH)/pkg/mod/github.com/jipanyang/gnxi@v0.0.0-20181221084354-f0a90cca6fd0/* vendor/github.com/jipanyang/gnxi/
# 	#$(MGMT_COMMON_DIR)/patches/apply.sh vendor
# 	#chmod -R u+w vendor
# 	#patch -d vendor -p0 < patches/gnmi_cli.all.patch
# 	#patch -d vendor -p0 < patches/gnmi_set.patch
# 	#patch -d vendor -p0 < patches/gnmi_get.patch
# 	#patch -d vendor -p0 < patches/gnmi_path.patch
# 	#patch -d vendor -p0 < patches/gnmi_xpath.patch
# 	#git apply patches/0001-Updated-to-filter-and-write-to-file.patch
# 	tar -zxf ./src_pkg/vendor.tar.gz
# 	touch $@

# go-deps: $(GO_DEPS)

# go-deps-clean:
# 	$(RM) -r vendor

snmp-trap:
ifeq ($(CROSS_BUILD_ENVIRON),y)
	$(GO) build -o ${GOBIN}/telemetry -mod=vendor $(BLD_FLAGS) github.com/sonic-net/sonic-gnmi/telemetry
	$(GO) build -o ${GOBIN}/dialout_client_cli -mod=vendor $(BLD_FLAGS) github.com/sonic-net/sonic-gnmi/dialout/dialout_client_cli
	$(GO) build -o ${GOBIN}/gnmi_get -mod=vendor github.com/jipanyang/gnxi/gnmi_get
	$(GO) build -o ${GOBIN}/gnmi_set -mod=vendor github.com/jipanyang/gnxi/gnmi_set
	$(GO) build -o ${GOBIN}/gnmi_cli -mod=vendor github.com/openconfig/gnmi/cmd/gnmi_cli
	$(GO) build -o ${GOBIN}/gnoi_client -mod=vendor github.com/sonic-net/sonic-gnmi/gnoi_client
	$(GO) build -o ${GOBIN}/gnmi_dump -mod=vendor github.com/sonic-net/sonic-gnmi/gnmi_dump
else
	$(GO) install -mod=vendor *.go
endif

# swsscommon_wrap:
# 	make -C swsscommon

DBCONFG = $(DBDIR)/database_config.json

$(DBCONFG): testdata/database_config.json
	sudo mkdir -p ${DBDIR}
	sudo cp ./testdata/database_config.json ${DBDIR}

# check_gotest: $(DBCONFG) $(ENVFILE)
# 	echo 'check_gotest enter'

clean:
	$(RM) -r build
	# $(RM) -r vendor

install:
	$(INSTALL) -D $(BUILD_DIR)/portmonitor_trap $(DESTDIR)/usr/sbin/portmonitor_trap

deinstall:
	rm $(DESTDIR)/usr/sbin/portmonitor_trap


