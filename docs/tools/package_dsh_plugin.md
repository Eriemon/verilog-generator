# 构建 DSH 插件归档

`build` 在临时 npm 打包目录中按厂商分组映射将独立技能源目录移至 skills 的直接子级。每次搬移完整专题目录，随后移除临时分组索引。源码位置保持按厂商组织。

`build` 把安装载荷回执、插件清单、注册配置、index.js 和包内最终 README 作为 SHA-256 输入，将结果写入临时包的 package.json。运行时可识别同版本号下的不同构建；仓库清单不写入派生字段。

tools/package_dsh_plugin.py 的 build 复用标准 package 构造临时套件，核对插件清单与 VERSION，将注册代码、Cordis patch 放在包根。npm pack 按 package.json 的 files 白名单取文件，离线打包并禁用生命周期脚本，成功后替换目标目录的同版本归档。默认输出 dist/，--out-dir 可指定其他目录。源码、虚拟环境与用户 profile 不被修改。

`build` 在打包暂存目录把插件自身的 `plugins/deepseek-harness/README.md` 写为 npm 包首页。仓库中英文首页和 ZIP 保留原文。插件的 package.json 提供搜索结果简介，版本与根 VERSION 一致。包首页、入口脚本和插件清单均参与最终构建摘要。

`npm_readme` 只处理代码围栏以外的链接。相对图片地址指向对应版本标签的原始媒体，相对文档地址指向该标签的 GitHub 页面，已有绝对链接保持不变。视频指向仓库可公开播放的演示区。更新版本时同步维护插件首页的版本亮点与安装示例。
