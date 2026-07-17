/*
 * Simple app. to do memory accesses via /dev/mem.
 *
 * $Id: io.c,v 1.5 2000/08/21 09:01:57 richard Exp $
 *
 * $Id: io.c,v 1.6 2021/10/13 jianing.ren Exp $
 * add pcie bar access if /dev/mem is unavailable.
 *
 * Copyright (c) Richard Hirst <rhirst@linuxcare.com>
 */

#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <sys/mman.h>
#include <sys/types.h>
#include <sys/stat.h>
#include <fcntl.h>
#include <errno.h>

#ifndef FALSE
#define FALSE 0
#define TRUE (!FALSE)
#endif

#ifdef MMAP64
#define mmap mmap64
#endif

#define RNPM_BAR4_BYTES_SIZE (1 * 1024 * 1024)

static char *argv0;
static int step = 0;
static int pcs_lane = 0;
static int pcs_flag = 0;

/* pcs reg */
#define RNPM_SERDES (0x40000)
#define RNPM_PCS_OFFSET (0x1000)
#define RNPM_PCS_BASE(i) (RNPM_SERDES + RNPM_PCS_OFFSET * (i))

#define rd32(addr, off) (*((uint32_t *)((addr) + (off))))
#define wr32(addr, off, reg) (*((uint32_t *)((addr) + (off))) = (reg))

static void usage(void)
{
	fprintf(stderr,
		"Raw memory i/o utility - $Revision: 1.6 $\n\n"
		"%s -v -r|w [-n <num>] [-s <bdf> -b <bar>] <addr> [<value>]\n\n"
		"    -v         Verbose, asks for confirmation\n"
		"    -n <num>   Length in bytes of area to access (defaults to\n"
		"               one access, or whole file length)\n"
		"    -r|w       Read from or Write to memory (default read)\n"
		"    -s <bdf>   Mmap PCIe bar rather than /dev/mem\n"
		"    -b <bar>   PCIe bar index, only valid with -p (default 4)\n"
		"    -f <bar>   read reg skip step (unit 4 bytes)\n"
		"    -p <lane>  pcs lane num\n"
		"    <addr>     The memory address to access\n"
		"    <val>      The value to write (implies -w)\n\n"
		"Examples:\n"
		"    %s -s 0000:03:00.0 -b 0 0x8000 -n 32       Read 32 DWORD from bar0\n"
		"    %s -s 0000:03:00.0 -b 2 -w 0x8000 0x11     Write DWORD to bar2\n"
		"\n"
		"Note access size (-1|2|4|8) does not apply to file based accesses. And\n"
		"it is very likely that memread/memwrite fails due to default 64bit access\n",
		argv0, argv0, argv0, argv0, argv0, argv0, argv0, argv0);
	exit(1);
}

static uint32_t rnpm_read_pcs(uint8_t *base_addr, int num, uint32_t off)
{
	uint32_t reg_hi, reg_lo;
	uint32_t value;
	reg_hi = off >> 8;
	reg_lo = (off & 0xff) << 2;

	wr32(base_addr, RNPM_PCS_BASE(num) + (0xff << 2), reg_hi);
	value = rd32(base_addr, RNPM_PCS_BASE(num) + reg_lo);
	printf("addr:0x%04x  val:0x%04x\n", off, value);
	return value;
}

static void rnpm_write_pcs(uint8_t *base_addr, int num, uint32_t off,
			   uint32_t value)
{
	uint32_t reg_hi, reg_lo;
	reg_hi = off >> 8;
	reg_lo = (off & 0xff) << 2;

	wr32(base_addr, RNPM_PCS_BASE(num) + (0xff << 2), reg_hi);
	wr32(base_addr, RNPM_PCS_BASE(num) + reg_lo, value);

	rnpm_read_pcs(base_addr, num, off);
}

static void memread_memory(unsigned long phys_addr, uint8_t *addr, int len,
			   int iosize)
{
	int i;

	while (len) {
		printf("%08lx: ", phys_addr);
		i = 0;
		while (i < 16 && len) {
			switch (iosize) {
			case 1:
				printf(" %02x", *(uint8_t *)addr);
				break;
			case 2:
				printf(" %04x", *(uint16_t *)addr);
				break;
			case 4:
				printf(" %08x", *(uint32_t *)addr);
				break;
			case 8:
				printf(" %016lx", *(uint64_t *)addr);
				break;
			}
			i += iosize;
			if (step == 0)
				addr += iosize;
			else
				addr += step;
			len -= iosize;
		}
		if (step == 0)
			phys_addr += 16;
		else
			phys_addr += (16 / 4) * step;
		printf("\n");
	}
}

static void write_memory(uint8_t *addr, int len, int iosize,
			 unsigned long value)
{
	switch (iosize) {
	case 1:
		while (len) {
			*(uint8_t *)addr = value;
			len -= iosize;
			addr += iosize;
		}
		break;
	case 2:
		while (len) {
			*(uint16_t *)addr = value;
			len -= iosize;
			addr += iosize;
		}
		break;
	case 4:
		while (len) {
			*(uint32_t *)addr = value;
			len -= iosize;
			addr += iosize;
		}
		break;
	case 8:
		while (len) {
			*(uint64_t *)addr = value;
			len -= iosize;
			addr += iosize;
		}
		break;
	}
}

int main(int argc, char **argv)
{
	int mfd, req_len = 0, opt;
	uint8_t *real_io;
	unsigned long real_len, real_addr, req_addr, req_value = 0, offset;
	char *endptr;
	int memread = TRUE;
	int iosize = 4;
	char *pcie_bdf = NULL;
	char mem_src[256];
	int bar_index = 4;
	int verbose = 0;

	argv0 = argv[0];
	opterr = 0;
	if (argc == 1)
		usage();

	while ((opt = getopt(argc, argv, "hvrwn:s:b:f:p:")) > 0) {
		switch (opt) {
		case 'h':
			usage();
		case 'v':
			verbose = 1;
			break;
		case 'r':
			memread = TRUE;
			break;
		case 'w':
			memread = FALSE;
			break;
		case 'n':
			req_len = strtoul(optarg, &endptr, 0);
			if (*endptr) {
				fprintf(stderr, "Bad <size> value '%s'\n",
					optarg);
				exit(1);
			}
			break;
		case 's':
			pcie_bdf = strdup(optarg);
			break;
		case 'b':
			bar_index = atoi(optarg);
			break;
		case 'f':
			step = strtoul(optarg, &endptr, 0);
			break;
		case 'p':
			pcs_lane = strtoul(optarg, &endptr, 0);
			pcs_flag = 1;
			break;
		default:
			fprintf(stderr, "Unknown option: %c\n", opt);
			usage();
		}
	}

	if (pcie_bdf) {
		snprintf(
			mem_src, sizeof(mem_src),
			"if [ `cat /sys/bus/pci/devices/%s/enable` = 0 ];"
			"then echo 1 > /sys/bus/pci/devices/%s/enable; fi",
			pcie_bdf, pcie_bdf);
		if (system(mem_src)) {
			fprintf(stderr, "Enable PCIe device %s failed!\n",
				pcie_bdf);
			exit(1);
		}

		snprintf(mem_src, sizeof(mem_src),
			 "/sys/bus/pci/devices/%s/resource%d", pcie_bdf,
			 bar_index);
	} else {
		strncpy(mem_src, "/dev/mem", sizeof(mem_src));
	}

	if (optind == argc) {
		fprintf(stderr, "No address given\n");
		exit(1);
	}
	req_addr = strtoul(argv[optind], &endptr, 0);
	if (*endptr) {
		fprintf(stderr, "Bad <addr> value '%s'\n", argv[optind]);
		exit(1);
	}
	optind++;
	if (optind < argc)
		memread = FALSE;
	if (!memread && optind == argc) {
		fprintf(stderr, "No value given for WRITE\n");
		exit(1);
	}
	if (!memread) {
		req_value = strtoul(argv[optind], &endptr, 0);
		if (*endptr) {
			fprintf(stderr, "Bad <value> value '%s'\n",
				argv[optind]);
			exit(1);
		}
		optind++;
	}

	if (optind < argc) {
		fprintf(stderr, "Too many arguments '%s'...\n",
			argv[optind]);
		exit(1);
	}

	if (!req_len)
		req_len = iosize;
	else
		req_len = req_len * iosize;

	real_addr = req_addr & ~4095;
	offset = req_addr - real_addr;
	real_len = req_len + offset;
	real_len = (real_len + 4095) & ~4095;
	if (real_addr + real_len < real_addr) {
		fprintf(stderr,
			"Aligned addr+len exceeds top of address space\n");
		exit(1);
	}
	if (verbose)
		printf("Attempting to map 0x%lx bytes at address 0x%08lx\n",
		       real_len, real_addr);

	mfd = open(mem_src, O_RDWR | O_SYNC);
	if (mfd == -1) {
		fprintf(stderr, "open %s: %s\n", mem_src, strerror(errno));
		exit(1);
	}
	if (verbose)
		printf("open(%s) ok\n", mem_src);

	if (pcs_flag) {
		real_io = mmap(NULL, RNPM_BAR4_BYTES_SIZE,
			       PROT_READ | PROT_WRITE, MAP_SHARED, mfd, 0);
		if (real_io == (void *)(-1)) {
			fprintf(stderr, "mmap() failed: %s\n",
				strerror(errno));
			exit(1);
		}

		if (verbose)
			printf("mmap() ok\n");

		if (verbose) {
			int c;

			printf("OK? ");
			fflush(stdout);
			c = getchar();
			if (c != 'y' && c != 'Y') {
				printf("Aborted\n");
				exit(1);
			}
		}
		if (memread) {
			rnpm_read_pcs(real_io, pcs_lane, req_addr);
		} else {
			rnpm_write_pcs(real_io, pcs_lane, req_addr,
				       req_value);
		}
	} else {
		real_io = mmap(NULL, real_len,
			       memread ? PROT_READ : PROT_WRITE,
			       MAP_SHARED, mfd, real_addr);
		if (real_io == (void *)(-1)) {
			fprintf(stderr, "mmap() failed: %s\n",
				strerror(errno));
			exit(1);
		}
		if (verbose)
			printf("mmap() ok\n");

		if (verbose) {
			int c;

			printf("OK? ");
			fflush(stdout);
			c = getchar();
			if (c != 'y' && c != 'Y') {
				printf("Aborted\n");
				exit(1);
			}
		}
		if (memread)
			memread_memory(req_addr, real_io + offset, req_len,
				       iosize);
		else
			write_memory(real_io + offset, req_len, iosize,
				     req_value);
	}

	close(mfd);

	return 0;
}
