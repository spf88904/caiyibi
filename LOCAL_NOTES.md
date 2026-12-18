# 本地运行笔记

## 重启后如何启动 PostgreSQL

本机数据库不是 Docker。PostgreSQL 16.16 装在 conda 环境里，程序目录是 `D:\caiyibi-local\pg-env`，数据目录是 `D:\caiyibi-local\pgdata`。`pg_ctl` 不在 PATH 中，重启后用下面这条完整命令启动。`-l` 指定日志文件，这样关闭终端后服务也能继续跑：

```bat
D:\caiyibi-local\pg-env\Library\bin\pg_ctl.exe -D D:\caiyibi-local\pgdata -l D:\caiyibi-local\pg.log start
```

查看是否已经在运行：

```bat
D:\caiyibi-local\pg-env\Library\bin\pg_ctl.exe -D D:\caiyibi-local\pgdata status
```

应用连接的是本机 `localhost:5432`，数据库名 `caiyibi`，用户 `postgres`。密码写在 `backend/.env` 的 `DATABASE_URL` 里。

## PostgreSQL 连接崩溃（0xC0000142）

本机曾出现：postmaster 能监听，但一有客户端连接，backend 子进程以异常 `0xC0000142`（DLL 初始化失败 / 共享内存映射失败）退出，整库随后关掉。

在 `D:\caiyibi-local\pgdata\postgresql.conf` 做了这些调整后恢复可连（改前备份：`postgresql.conf.bak-agent`）：

```conf
max_connections = 20
shared_buffers = 16MB
huge_pages = off
dynamic_shared_memory_type = windows
```

注意：用编辑器改 conf 时不要写入 UTF-8 BOM，否则 PostgreSQL 会报 conf 语法错误起不来。应用 `.NET UTF8Encoding(false)` 或确认文件以 `#` 开头而非 BOM。

若再次出现同类崩溃，可先确认上述三项仍在，再尝试用干净 PATH 启动：

```bat
set PATH=D:\caiyibi-local\pg-env\Library\bin;%SystemRoot%\System32;%SystemRoot%
D:\caiyibi-local\pg-env\Library\bin\pg_ctl.exe -D D:\caiyibi-local\pgdata -l D:\caiyibi-local\pg.log start
```
