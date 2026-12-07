# 统计显著性检验：简单示例与原始代码

你已经跑出了模型结果，接下来只需要：**打开一个脚本 → 替换里面的数字 → 运行脚本 → 看 p 值。**

`simple/` 中的四个脚本独立可运行，只用 NumPy / SciPy。下面所有数字都是演示数据，请替换成自己的实验结果。`original/` 保存对应的上游原始代码，方便对照阅读。

## 目录

```text
rec-significance/
├── simple/                         # 已经有数字时，用这里的四个脚本
│   ├── paired_ttest.py
│   ├── randomization_test.py
│   ├── paired_bootstrap.py
│   └── user_ttest_wilcoxon.py
├── original/                       # 从四个参考仓库保存的原始文件
│   ├── recbole/
│   │   ├── significance_test.py
│   │   └── LICENSE
│   ├── recarena/
│   │   ├── bootstrap_analysis.py
│   │   ├── LICENSE
│   │   └── NOTICE
│   ├── neuir/
│   │   ├── main.py
│   │   └── config.json
│   └── arnavb11/
│       └── significance_test.py
├── README.md
├── REFERENCES.md                    # 来源、代码差异和许可证说明
├── requirements.txt                # simple/ 所需的 NumPy 和 SciPy
└── LICENSE
```

**平时填数字运行，打开 `simple/`；想看作者原来的实现，打开 `original/`。** 原始文件保持下载内容，不修改其中的代码、参数和注释。本仓库保存相关文件，没有复制四个完整项目。

下面命令均在 `rec-significance/` 根目录执行。

## 1. 安装

```bash
python -m pip install numpy scipy
```

已经安装这两个库时，可以直接运行。无需安装本项目，也无需准备 CSV 或配置文件。

## 2. 我有多随机种子的结果：先看这个

打开 [simple/paired_ttest.py](simple/paired_ttest.py)，把两个字典里的数字替换成你的结果：

```python
# 固定数据划分和测试用户，两个模型分别在这些训练 seed 下运行。
seed_ids = [11, 22, 33, 44, 55]
# 每个数字是该次训练结束后的整体测试指标，按相同 seed 顺序填写。
result_ours = {
    "Recall@20": [0.1142, 0.1168, 0.1151, 0.1173, 0.1139],
    "NDCG@20":   [0.0521, 0.0534, 0.0528, 0.0531, 0.0525],
}
result_baseline = {
    "Recall@20": [0.1101, 0.1123, 0.1117, 0.1132, 0.1108],
    "NDCG@20":   [0.0506, 0.0514, 0.0509, 0.0512, 0.0511],
}
```

这个示例中的指标和编号分别是：

- **Recall@20**：每位用户前 20 个推荐物品命中的相关物品占其测试相关物品的比例，再对测试用户求平均。
- **NDCG@20**：每位用户前 20 个推荐物品的排序质量，再对测试用户求平均。
- **seed 11、22、33、44、55**：五个训练随机种子，分别对应五次已经完成的训练。
- **每个数字**：某一个 seed 下、某一个模型在整批测试用户上的平均指标。例如 `0.1142` 是 Ours 在 seed=11 下的整体 Recall@20。

这组演示数据的对应关系是：

| 训练 seed | Ours 整体 Recall@20 | Baseline 整体 Recall@20 | Ours 整体 NDCG@20 | Baseline 整体 NDCG@20 |
| --- | --- | --- | --- | --- |
| 11 | 0.1142 | 0.1101 | 0.0521 | 0.0506 |
| 22 | 0.1168 | 0.1123 | 0.0534 | 0.0514 |
| 33 | 0.1151 | 0.1117 | 0.0528 | 0.0509 |
| 44 | 0.1173 | 0.1132 | 0.0531 | 0.0512 |
| 55 | 0.1139 | 0.1108 | 0.0525 | 0.0511 |

这里 `@20` 表示每位用户的推荐列表截断位置，列表长度 5 表示训练运行次数。每个数字已经在用户层面求过平均，随后检验的是五次配对运行的差值。

**一个列表始终对应一个指标。** 有 10 个 seed 就修改 `seed_ids` 并填 10 个数字；只有一个指标就保留字典中的一行。两个模型相同位置必须对应同一次合理配对的运行，例如相同数据划分下的同一个 seed。

运行：

```bash
python simple/paired_ttest.py
```

输出先列出每个 seed 的指标明细，再给出两组 Mean ± Std、均值差、t 值和 p 值。标准差使用 `ddof=1`，这里描述的是跨 seed 波动。

上面这组演示数字的 Recall 汇总输出为：

```text
Ours 跨 seed Mean ± Std:     0.115460 ± 0.001527
Baseline 跨 seed Mean ± Std: 0.111620 ± 0.001219
跨 seed 均值差: +0.003840
t=14.9927, p=0.000115309
存在显著差异（p < 0.05）
```

它对应你提供的 RecBole 脚本：`run_test(...)` 得到的字典，直接换成已经跑出的数字；随后调用的核心仍是：

```python
from scipy import stats

# 整体 Recall@20，依次对应 seed 11、22、33、44、55。
ours_recall20_per_seed = [0.1142, 0.1168, 0.1151, 0.1173, 0.1139]
baseline_recall20_per_seed = [0.1101, 0.1123, 0.1117, 0.1132, 0.1108]

t_stat, p_value = stats.ttest_rel(ours_recall20_per_seed, baseline_recall20_per_seed,
                                alternative="two-sided")
print("t =", t_stat, "p =", p_value)
```

只想在自己的代码里做一次检验，复制上面这段即可。

## 3. 其他几种检验怎么用

| 你手上有什么数字 | 打开哪个脚本 | 每个数字代表什么 |
| --- | --- | --- |
| 同一个指标、多次 seed 运行的结果 | [simple/paired_ttest.py](simple/paired_ttest.py) | 某个 seed 的整体 Recall@20 或整体 NDCG@20 |
| 同一个指标、每个 Query 的得分 | [simple/randomization_test.py](simple/randomization_test.py) | 固定一次评测中某个查询的 NDCG@20 |
| 同一个指标、每个用户的得分，希望做 Bootstrap | [simple/paired_bootstrap.py](simple/paired_bootstrap.py) | 示例为固定 seed 下某一个用户的 NDCG@20 |
| 同一个指标、每个用户的得分，希望做 t-test / Wilcoxon | [simple/user_ttest_wilcoxon.py](simple/user_ttest_wilcoxon.py) | 固定 seed 下某一个用户的 NDCG@20 |

后三个脚本都需要两个模型在相同 Query／用户上的得分。以 Bootstrap 的 **NDCG@20** 示例为例，需要填写：

```python
user_ids = ["u1", "u2", "u3", "u4", "u5", "u6", "u7", "u8", "u9", "u10"]
ours_ndcg20 = np.array([0.40, 0.10, 0.30, 0.00, 0.50, 0.20, 0.60, 0.30, 0.20, 0.40])
baseline_ndcg20 = np.array([0.30, 0.20, 0.25, 0.10, 0.40, 0.15, 0.50, 0.35, 0.10, 0.30])
```

第一个数字都是 u1 的 NDCG@20，第二个数字都是 u2 的 NDCG@20，依次类推。可以有几千个数字，数量不限；**必须确认两个模型的用户／Query 相同且顺序一致。** 给数组标上 ID 仍需核对原始评测结果，脚本无法验证每个分数是否确实属于该用户。

### Query 级随机化检验

这个脚本比较**固定训练 seed=11 的两个检索模型，对同一批测试查询的逐查询 NDCG@20**。

- **NDCG@20**：某一个查询前 20 条检索结果的排序质量，通常取值 0~1，越大越好。
- **q1～q10**：10 个不同测试查询的编号。例如 q1 可以表示“无线耳机”这一查询，q2 可以表示“跑步鞋”这一查询；它们是演示查询。
- **每个数字**：某个模型对一个查询算出的 NDCG@20。例如第一对 `0.40 / 0.30` 表示 Ours 与 Baseline 对同一个 q1 的得分。

打开脚本，替换 `query_ids`、`ours_ndcg20`、`baseline_ndcg20`：

```python
query_ids = ["q1", "q2", "q3", "q4", "q5", "q6", "q7", "q8", "q9", "q10"]
# 每一列位置对应上面同一个查询。
ours_ndcg20 = np.array([0.40, 0.10, 0.30, 0.00, 0.50, 0.20, 0.60, 0.30, 0.20, 0.40])
baseline_ndcg20 = np.array([0.30, 0.20, 0.25, 0.10, 0.40, 0.15, 0.50, 0.35, 0.10, 0.30])
```

`@20` 是每个查询的检索结果截断位置，数组长度 10 是查询数量。需要已经计算好的逐查询指标，只有两个模型的整体均值无法做这项配对检验。

运行：

```bash
python simple/randomization_test.py
```

输出先列出每个 Query 的两组 NDCG@20，再给出跨查询的均值和双侧 p 值。本例查询平均值为 0.300000 和 0.265000。

每次随机交换同一 Query 上两个模型的得分，例如把 q1 的 `0.40 / 0.30` 换成 `0.30 / 0.40`，查询身份保持不变。重复 10000 次，采用 `(count+1)/(10000+1)` 计算 p 值。分析随机种子固定为 42，与标记训练结果的 seed=11 分开。

### 用户级配对 Bootstrap

这个脚本对应一个明确的演示实验：**两个模型都已经在训练 seed=11 下完成训练，在同一测试集的 10 位用户上比较 NDCG@20。**

- **NDCG@20**：衡量每位用户的前 20 个推荐物品的排序质量，通常取值 0~1，越大越好。`20` 是推荐列表的截断位置。
- **u1～u10**：10 位不同测试用户的代号，例如 u1 对应测试集中的一位用户，u2 对应另一位。实际用户 ID 可以是任意编号。
- **每个数字**：某一个模型对某一位用户算出的 NDCG@20。数组中有 10 个数字，是因为这个演示有 10 位用户。
- **训练 seed=11**：标记这批评测结果来自哪次训练；Bootstrap 使用的抽样随机种子为 42。

输入的对应关系如下，所有数字均为演示数据：

| 测试用户 | Ours 的 NDCG@20 | Baseline 的 NDCG@20 |
| --- | --- | --- |
| u1 | 0.40 | 0.30 |
| u2 | 0.10 | 0.20 |
| u3 | 0.30 | 0.25 |
| u4 | 0.00 | 0.10 |
| u5 | 0.50 | 0.40 |
| u6 | 0.20 | 0.15 |
| u7 | 0.60 | 0.50 |
| u8 | 0.30 | 0.35 |
| u9 | 0.20 | 0.10 |
| u10 | 0.40 | 0.30 |

例如第一行表示：Ours 给用户 u1 的前 20 个推荐物品得到 NDCG@20=0.40；Baseline 给**同一用户 u1**的前 20 个推荐物品得到 NDCG@20=0.30。

实际使用时，将 `user_ids`、`ours_ndcg20`、`baseline_ndcg20` 替换成自己的全部测试用户及对应得分。脚本使用已经计算好的逐用户指标，不负责从推荐列表计算 NDCG@20。如果你只有论文表格中的两个整体平均值，还需要从评测代码导出逐用户 NDCG@20。

运行：

```bash
python simple/paired_bootstrap.py
```

对用户有放回抽样 10000 次，每次两个模型抽取相同用户。例如抽中 u3、u1、u3、u10……，就同时取两个模型在这些用户上的指标，u3 在两组中都出现两次。

输出先列出“用户—Ours NDCG@20—Baseline NDCG@20”的明细，再给出用户平均 NDCG@20 及其 95% CI、均值差及其 95% CI，以及 RecArena 参考算法的百分位尾部近似 p 值。本例的两组用户平均值分别为 0.300000 和 0.265000，差值为 +0.035000；平均范围是表中的这 10 位用户。

这个简单脚本使用参考代码的近似算法，有限次采样可能得到 p=0，不表示真实概率严格为零。多 seed 的 Mean ± Std 可使用第 2 节脚本；用户级 Bootstrap 每个 seed 单独做。

### 用户级 Paired t-test 与 Wilcoxon

这个脚本与 Bootstrap 示例采用同一组演示数据：**固定训练 seed=11，比较两个模型对同一批 10 位测试用户的逐用户 NDCG@20**。u1～u10 的含义和分数对应关系见上面的用户数据表。

需要修改 `user_ids`、`ours_ndcg20`、`baseline_ndcg20`，每个位置仍对应同一位用户。例如第一对 `0.40 / 0.30` 是两个模型对用户 u1 的 NDCG@20；它们不是不同训练 seed 的整体指标。

运行：

```bash
python simple/user_ttest_wilcoxon.py
```

输出先列出逐用户分数和用户平均 NDCG@20，再给出两种检验各自的统计量和 p 值。本例 t-test 的 p 约为 0.225950，Wilcoxon 的 p 约为 0.275391（SciPy 1.8.0）；并列差值的处理随 SciPy 版本可能有所不同。

t-test 在用户级配对差值上检验均值是否为 0；Wilcoxon 检验差值分布关于 0 的对称性，两者假设不同。两个检验都使用逐用户结果，不需要重新训练模型，也不需要把多个 seed 的用户数据混在一起。

## 4. p 值怎么看

- **p < 0.05**：在对应检验假设下，达到这里设置的显著差异阈值。
- **p >= 0.05**：未达到显著差异阈值，不等于证明两个模型相同。
- **显著差异不等于显著提升**：还要看均值和指标方向。Recall / NDCG 通常越大越好，RMSE 越小越好。

t-test 示例默认 `alternative="two-sided"`，表示检验是否有差异。若事先确定检验“ours 是否更大”，改为 `"greater"`；检验“ours 是否更小”，改为 `"less"`。原 RecBole 脚本固定使用 less，本示例将方向写明。

不要把 Recall、NDCG、Precision 等不同指标的数值放进同一个列表做配对检验，也不要只用最终表格中的两个平均值做配对检验。需要同一指标的多次配对运行，或者对应用户／Query 的逐样本得分。

用户级脚本按固定 seed 使用；不同用户／Query 应是适当的独立分析单位。多个 seed 的用户数据不要直接拼成独立样本。

这些短脚本输出**原始 p 值**。有大量指标或模型比较时，应确定多重比较校正方案；t-test 的小样本推断还依赖配对差值的正态性假设。

## 5. 简单脚本与原始代码的对应关系

| 来源 | 填数字使用的简单脚本 | 本地保存的上游原始代码 |
| --- | --- | --- |
| [RecBole](https://github.com/RUCAIBox/RecBole/blob/master/significance_test.py) | [paired_ttest.py](simple/paired_ttest.py) | [significance_test.py](original/recbole/significance_test.py) |
| [NEUIR](https://github.com/NEUIR/Statistical-significance) | [randomization_test.py](simple/randomization_test.py) | [main.py](original/neuir/main.py)、[config.json](original/neuir/config.json) |
| [RecArena](https://github.com/amazon-science/RecArena/blob/main/src/rec_arena/experiments/bootstrap_analysis.py) | [paired_bootstrap.py](simple/paired_bootstrap.py)；Mean ± Std 见 [paired_ttest.py](simple/paired_ttest.py) | [bootstrap_analysis.py](original/recarena/bootstrap_analysis.py) |
| [ArnavB11](https://github.com/ArnavB11/recommender-systems/blob/main/significance_test.py) | [user_ttest_wilcoxon.py](simple/user_ttest_wilcoxon.py) | [significance_test.py](original/arnavb11/significance_test.py) |

## 6. 原始代码需要什么

`original/` 用于保留和对照作者实现。要运行原始流程，需要按上游项目准备其环境与数据：

| 原始代码 | 所需环境和输入 |
| --- | --- |
| RecBole | RecBole、SciPy，两个模型的配置文件和数据集；脚本会重新训练多次 |
| RecArena | NumPy、Pandas，原项目命名格式的 NPZ 用户指标文件；读取 S3 时还需要 boto3 |
| NEUIR | 配置中的 TREC、qrels 文件和 trec_eval 程序；`config.json` 保留作者原有路径，需要按实际环境修改后使用 |
| ArnavB11 | NumPy、Pandas、SciPy，以及原项目生成的 `results/<dataset>/peruser_results_<dataset>.pkl` |

根目录的 `requirements.txt` 只列出 `simple/` 的依赖；如果已经有实验数字，按前面的四条简单命令运行即可。

来源、原文件的校验信息与算法差异见 [REFERENCES.md](REFERENCES.md)。`simple/` 和本项目新编写内容采用根目录 [MIT License](LICENSE)；`original/` 保留上游的作者信息和授权说明，不统一套用根目录许可证。
