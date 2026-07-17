// SPDX-License-Identifier: GPL-2.0
#include <linux/module.h>      // 模块基础
#include <linux/kernel.h>      // printk
#include <linux/init.h>        // __init / __exit
#include <linux/i2c.h>         // i2c_client / i2c_driver
#include <linux/slab.h>        // devm_kzalloc
#include <linux/hwmon.h>           // hwmon_device_register_with_groups
#include <linux/hwmon-sysfs.h>     // SENSOR_DEVICE_ATTR
#include <linux/mutex.h>           // 保护 i2c 访问

static const struct i2c_device_id led_cpld_id[] = {
    { "led_cpld", 0 },
    { }   // sentinel,必须留
};
MODULE_DEVICE_TABLE(i2c, led_cpld_id);

static int led_cpld_probe(struct i2c_client *client,
                          const struct i2c_device_id *id)
{
    dev_info(&client->dev, "led_cpld probe at 0x%02x bus %d\n",
             client->addr, client->adapter->nr);

    // TODO 等寄存器手册:
    //   1. devm_kzalloc 分配 driver private data
    //   2. 读 chip id / version 寄存器,验证芯片身份
    //   3. devm_hwmon_device_register_with_groups 注册 hwmon
    //   4. i2c_set_clientdata 把 private data 关联到 client

    return 0;
}

static int led_cpld_remove(struct i2c_client *client)
{
    dev_info(&client->dev, "led_cpld remove\n");
    // 用 devm_ 系列分配的资源会自动清理,通常这里啥也不用做
    return 0;
}

static struct i2c_driver led_cpld_driver = {
    .driver = {
        .name  = "led_cpld",
        .owner = THIS_MODULE,
    },
    .probe    = led_cpld_probe,
    .remove   = led_cpld_remove,
    .id_table = led_cpld_id,
};

module_i2c_driver(led_cpld_driver);
/*
上方代码等价于下方代码
static int __init led_cpld_init(void) { return i2c_add_driver(&led_cpld_driver); }
static void __exit led_cpld_exit(void) { i2c_del_driver(&led_cpld_driver); }
module_init(led_cpld_init);
module_exit(led_cpld_exit);
*/

MODULE_LICENSE("GPL");
MODULE_AUTHOR("Infrawaves Technology");
MODULE_DESCRIPTION("infrawaves ms8836 LED CPLD driver");
MODULE_VERSION("0.1");
