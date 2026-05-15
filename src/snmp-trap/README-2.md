1. 代码路径

snmp-trap/src/main

2. 编译命令 

go build -mod=vendor *.go （-mod=vendor参数的意义是使用本地依赖库，而编译时无需再到github上去下载）



3. 可执行文件

snmp-trap/src/main/portmonitor_trap

4. 执行

./portmonitor_trap -h 

Usage of ./portmonitor_trap:
  -community string
        community
  -serverip string
        server ip

参数：serverip   填入服务器ip地址

参数：community 不填默认是”public“



