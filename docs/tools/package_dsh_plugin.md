# 构建 DSH 插件归档

tools/package_dsh_plugin.py 的 build 复用标准 package 构造临时套件，核对插件清单与 VERSION，将注册代码、Cordis patch 和插件说明放在包根。npm pack 按 package.json 的 files 白名单取文件，离线打包并禁用生命周期脚本，成功后替换目标目录的同版本归档。默认输出 dist/，--out-dir 可指定其他目录。源码、虚拟环境与用户 profile 不被修改。
