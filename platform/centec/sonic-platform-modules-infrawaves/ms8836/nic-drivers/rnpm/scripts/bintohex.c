/******************************************************************
 File Name   : test.c
 Author      : dongyb
 Mail        : dongyibo100@qq.com
 Created Time: 2021-12-16
 ******************************************************************/
#include <stdio.h>
#include <string.h>

int main(int argc, char **argv)
{
	char *file_name = NULL;
	FILE *fd_firmware;
	int rc;
	FILE *fd_temp;
	unsigned int data;
	char string[12];

	file_name = *(argv + 1);
	fd_firmware = fopen(file_name, "rb");
	fd_temp = fopen("firmware_temp", "w");

	while ((rc = fread(&data, 2, 2, fd_firmware)) != 0) {
		sprintf(string, "0x%08x\n", data);
		fwrite(string, 1, 11, fd_temp);
	}
	fclose(fd_firmware);
	fclose(fd_temp);
}
