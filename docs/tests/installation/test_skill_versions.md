# 技能版本回归

`tests/installation/test_skill_versions.py` 在临时目录建立真实 Git 仓库，通过 `sync_versions` 读取或写回技能版本。

- 创建、修改元数据、编辑参考页和单纯改变换行均保持初始版本。同一提交内两处正文改动只加一次。另测未提交正文、版本同步的幂等性及恢复旧正文的提交。
- 改名前后沿用同一逻辑技能。合并直接采用分支结果时保留分支的两次改动，实际编辑合并结果时额外计一次。字节对照覆盖 BOM、CRLF、其他 YAML 属性和正文内的分隔线。
- `test_suite_releases_do_not_affect_count` 分别提交套件次版本升级，以及套件主版本升级和正文修改。只有后者增加一次技能版本。提交前的修改保持上一次计数。
- `test_decimal_rollovers_in_committed_history` 在创建后连续提交 101 次正文修改，逐一核对第 1、9、10、11、99、100、101 次的结果，覆盖两次进位及进位后的下一次修改。

在仓库根目录运行 `python -m unittest discover -s tests/installation -p test_skill_versions.py`。
