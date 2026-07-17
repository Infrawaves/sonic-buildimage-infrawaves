#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>
#include <string.h>
#include <errno.h>
#include <signal.h>
#include <fcntl.h>
#include <ctype.h>
#include <termios.h>
#include <sys/types.h>
#include <sys/mman.h>

#define FATAL                                                                  \
	do {                                                                   \
		fprintf(stdout, "Error at line %d, file %s (%d) [%s]\n",       \
			__LINE__, __FILE__, errno, strerror(errno));           \
		exit(1);                                                       \
	} while (0)

#define MAP_SIZE (100 * getpagesize())
#define MAP_MASK (MAP_SIZE - 1)

void print_bin(unsigned int v)
{
	int i;
	printf("v: 0x%08x\n", v);

	for (i = 0; i < 32; i++) {
		printf(" %-2d", ((v >> (31 - i)) & 0x1) ? 1 : 0);
	}
	printf("\n");
	for (i = 31; i >= 0; i--) {
		printf("|%-2d", i);
	}
	printf("\n");
}

#ifndef BIT
#define BIT(nr) (1UL << (nr))
#endif

static unsigned int pcs_ioread32(void *pcs_base_regs, int pcs_reg)
{
	unsigned int reg_hi, reg_lo;

	reg_hi = pcs_reg >> 8;
	reg_lo = (pcs_reg & 0xff) << 2;

	*((unsigned int *)(pcs_base_regs + (0xff << 2))) = reg_hi;
	return *((unsigned int *)(pcs_base_regs + reg_lo));
}

static void pcs_iowrite32(void *pcs_base_regs, int pcs_reg, int value)
{
	unsigned int reg_hi, reg_lo;

	reg_hi = pcs_reg >> 8;
	reg_lo = (pcs_reg & 0xff) << 2;

	*((unsigned int *)(pcs_base_regs + (0xff << 2))) = reg_hi;
	*((unsigned int *)(pcs_base_regs + reg_lo)) = value;

	printf("write %x to %x\n", reg_hi, pcs_base_regs + (0xff << 2));
	printf("write %x to %x\n", value, pcs_base_regs + reg_lo);
}

#define VR_XS_PMA_SNPS_CR_CTRL (0x18000 + (0xa0)) /* 5.3.132 */
#define VR_XS_PMA_SNPS_CR_ADDR (0x18000 + (0xa1)) /* 5.3.133 */
#define VR_XS_PMA_SNPS_CR_DATA (0x18000 + (0xa2)) /* 5.3.134 */

#define pcs_ioread32_wait_cond(pcs_base_regs, pcs_reg, cond)                   \
	do {                                                                   \
		unsigned int _v;                                               \
		unsigned int reg_hi, reg_lo;                                   \
		reg_hi = pcs_reg >> 8;                                         \
		reg_lo = (pcs_reg & 0xff) << 2;                                \
		*((unsigned int *)(pcs_base_regs + (0xff << 2))) = reg_hi;     \
		while (1) {                                                    \
			_v = *((unsigned int *)(pcs_base_regs + reg_lo));      \
			if ((cond))                                            \
				break;                                         \
		}                                                              \
	} while (0)

int pcs_phy_cr_reg_read(void *pcs, int off)
{
	unsigned int v;

	/* wait busy [0] = 0 */
	pcs_ioread32_wait_cond(pcs, VR_XS_PMA_SNPS_CR_CTRL,
			       ((_v & BIT(0)) == 0));
	pcs_iowrite32(pcs, VR_XS_PMA_SNPS_CR_ADDR, off);
	v = pcs_ioread32(pcs, VR_XS_PMA_SNPS_CR_CTRL);
	pcs_iowrite32(pcs, VR_XS_PMA_SNPS_CR_CTRL, v & 1 /*!WR_RDN*/);

	v = pcs_ioread32(pcs, VR_XS_PMA_SNPS_CR_CTRL);
	pcs_iowrite32(pcs, VR_XS_PMA_SNPS_CR_CTRL, v | BIT(0) /*busy*/);

	/* wait busy [0] = 0 */
	pcs_ioread32_wait_cond(pcs, VR_XS_PMA_SNPS_CR_CTRL,
			       ((_v & BIT(0)) == 0));
	v = pcs_ioread32(pcs, VR_XS_PMA_SNPS_CR_DATA);
	return v;
}

int pcs_phy_cr_reg_write(void *pcs, int addr, int data)
{
	unsigned int v;

	/* wait busy [0] = 0 */
	pcs_ioread32_wait_cond(pcs, VR_XS_PMA_SNPS_CR_CTRL,
			       ((_v & BIT(0)) == 0));

	pcs_iowrite32(pcs, VR_XS_PMA_SNPS_CR_ADDR, addr);
	pcs_iowrite32(pcs, VR_XS_PMA_SNPS_CR_DATA, data);

	v = pcs_ioread32(pcs, VR_XS_PMA_SNPS_CR_CTRL);
	pcs_iowrite32(pcs, VR_XS_PMA_SNPS_CR_CTRL, v | BIT(1) /*WR_RDN*/);

	v = pcs_ioread32(pcs, VR_XS_PMA_SNPS_CR_CTRL);
	pcs_iowrite32(pcs, VR_XS_PMA_SNPS_CR_CTRL, v | BIT(0) /*busy*/);

	/* wait busy [0] = 0 */
	pcs_ioread32_wait_cond(pcs, VR_XS_PMA_SNPS_CR_CTRL,
			       ((_v & BIT(0)) == 0));

	return 0;
}

int main(int argc, char **argv)
{
	int fd, i;
	void *map_base, *virt_addr;
	unsigned int read_result, writeval, rcnt = 1;
	long target;
	int access_type = 'w';
	int do_write = 0;
	char *op;
	int hex_print = 1;
	int n;
	unsigned int reg;

	int pcs_phy_regs[] = {
		0x0040000, 0x0041000, 0x0042000, 0x0043000,
		0x0140000, 0x0141000, 0x0142000, 0x0143000,
	};

	if (argc < 4) {
		fprintf(stdout,
			"\nUsage:\t%s [r|w] { address } {pcs count} {pcs reg} { data } ]\n"
			"\n address bar4 address"
			"\n pcs count [0-7]"
			"\n pcs reg"
			"\n pcs data",
			argv[0]);
		exit(1);
	}
	op = argv[1];
	target = strtoul(argv[2], 0, 0);

	n = strtoul(argv[3], 0, 0);

	target += pcs_phy_regs[n];

	if (op[0] == 'w') {
		do_write = 1;
		reg = strtoul(argv[4], 0, 0);
		if (argc < 5)
			exit(1);
		writeval = strtoul(argv[5], 0, 0);
		printf("do write\n");
	} else { /* do read */
		do_write = 0;
		reg = strtoul(argv[4], 0, 0);
	}

	fd = open("/dev/mem", O_RDWR | O_SYNC);
	if (fd == -1)
		FATAL;
	fflush(stdout);

	/* Map one page */
	map_base = mmap(0, MAP_SIZE, PROT_READ | PROT_WRITE, MAP_SHARED, fd,
			target & ~MAP_MASK);
	if (map_base == (void *)-1)
		FATAL;
	fflush(stdout);

	virt_addr = map_base + (target & MAP_MASK);
	if (!do_write) {
		printf("read reg %x value %x\n", reg,
		       pcs_phy_cr_reg_read(virt_addr, reg));

	} else {
		printf("write reg %x value %x\n", reg, writeval);
		pcs_phy_cr_reg_write(virt_addr, reg, writeval);
	}

	fflush(stdout);

	if (munmap(map_base, MAP_SIZE) == -1)
		FATAL;
	close(fd);
	return read_result;
}
