# 参考代码与差异

`simple/` 中的四个脚本将输入替换为可以直接编辑的演示数字。`original/` 保存以下上游原始文件，下载时保留了原文、作者注释和文件结尾，没有改写代码。

| 参考来源 | 保存的原始代码 | 对应的简单脚本 |
| --- | --- | --- |
| [RecBole significance_test.py](https://github.com/RUCAIBox/RecBole/blob/master/significance_test.py) | [significance_test.py](original/recbole/significance_test.py) | [paired_ttest.py](simple/paired_ttest.py) |
| [NEUIR Statistical-significance](https://github.com/NEUIR/Statistical-significance) | [main.py](original/neuir/main.py)、[config.json](original/neuir/config.json) | [randomization_test.py](simple/randomization_test.py) |
| [RecArena bootstrap_analysis.py](https://github.com/amazon-science/RecArena/blob/main/src/rec_arena/experiments/bootstrap_analysis.py) | [bootstrap_analysis.py](original/recarena/bootstrap_analysis.py) | [paired_bootstrap.py](simple/paired_bootstrap.py) |
| [ArnavB11 significance_test.py](https://github.com/ArnavB11/recommender-systems/blob/main/significance_test.py) | [significance_test.py](original/arnavb11/significance_test.py) | [user_ttest_wilcoxon.py](simple/user_ttest_wilcoxon.py) |

## 原始文件的校验信息

下面是下载时上游返回的 Git blob SHA，标识文件内容，不是仓库 commit SHA。本地文件按 Git blob 算法计算后与这些值一致；后续上游更新不会自动修改本地副本。

| 本地文件 | Git blob SHA |
| --- | --- |
| `original/recbole/significance_test.py` | `5898834825faf7690f03929b82c06ebc010d91df` |
| `original/recarena/bootstrap_analysis.py` | `ae8d9ea9f784ffc3012a6f0d0b72e62d140ef1a2` |
| `original/neuir/main.py` | `33580e383602102eba9e6cda11c5e3db320e875f` |
| `original/neuir/config.json` | `f983f64fcbac1ac68eb11a5d587b2020ec20ce9c` |
| `original/arnavb11/significance_test.py` | `ae034f0977201dd742eab133a4831d8344e49cd1` |

## 与参考代码的差异

- RecBole 阅读版本固定使用 `alternative="less"`；示例 t-test 默认双侧 `two-sided`，可以自行改成 `greater` 或 `less`。
- NEUIR 阅读版本使用单侧随机化检验及 `count/B`；示例使用双侧绝对均值差、包含相等统计量、固定随机种子，以及 `(count+1)/(B+1)` 修正。
- Bootstrap 示例沿用 RecArena 的百分位尾部近似算法，p 值可能为 0；这不表示真实概率严格为零。
- 输入直接按列表位置配对，使用者需要确认相同位置对应相同 seed、用户或 Query。不会自动对齐 ID。
- 示例输出原始 p 值，没有自动做多重比较校正。

调用步骤、输入含义及结果解读见 [README.md](README.md)。演示数字并非真实实验数据。

## 许可证与作者信息

- 本项目新编写的 `simple/` 脚本和说明文档采用根目录的 [MIT License](LICENSE)。
- RecBole 原始文件保留其 [MIT License](original/recbole/LICENSE)，其中包含 RUCAIBox 的版权声明。
- RecArena 原始文件保留其 [Apache License 2.0](original/recarena/LICENSE) 和 [NOTICE](original/recarena/NOTICE)。
- 本次查看 NEUIR 和 ArnavB11 仓库根目录，未发现独立 LICENSE 文件，README 也未提供明确的代码许可证说明。这些原始文件未被重新授权为本项目的 MIT 内容；上游来源保留在上表中。
- NumPy、SciPy 等依赖遵循各自许可证。
