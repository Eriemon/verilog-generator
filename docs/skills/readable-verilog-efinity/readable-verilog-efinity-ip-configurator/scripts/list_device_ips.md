# list_device_ips

`main` 读取工程使用的系列和器件名，通过 Efinity 自带的 `IPMDesignAPI` 初始化当前器件，再用相同的条件调用 `get_ip_list`。逐项保留厂商返回的核标识。不能导入厂商 API 或目录为空时返回非零；有结果仅证明当前器件能看到所列 IP。配置、生成文件及实例接口另行核对。
