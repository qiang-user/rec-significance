"""多随机种子配对 t-test 示例：比较两个推荐模型的 Recall@20 和 NDCG@20。

场景：固定数据划分和测试用户，两个模型分别在 seed=11、22、33、44、55 下训练。
每个 seed 训练完成后，得到一组整体测试指标；下面均为演示数字。
Recall@20：每位用户前 20 个推荐物品命中的相关物品占其测试相关物品的比例，
           再按你的评测方案对测试用户求平均。
NDCG@20：每位用户前 20 个推荐物品的排序质量，再对测试用户求平均。
列表中的 5 个数字对应 5 次训练运行；每个数字已经是该次运行的用户平均指标。
运行：在项目根目录执行 python simple/paired_ttest.py。

参考：https://github.com/RUCAIBox/RecBole/blob/master/significance_test.py
"""

import numpy as np
from scipy import stats

# ===== 修改这里：填写每次训练结束后、整批测试用户上的平均指标 =====
seed_ids = [11, 22, 33, 44, 55]  # 训练随机种子；每个编号对应一次已经完成的训练。
# 列表位置：          seed 11  seed 22  seed 33  seed 44  seed 55
result_ours = {
    "Recall@20": [0.1142, 0.1168, 0.1151, 0.1173, 0.1139],
    "NDCG@20":   [0.0521, 0.0534, 0.0528, 0.0531, 0.0525],
}
result_baseline = {
    "Recall@20": [0.1101, 0.1123, 0.1117, 0.1132, 0.1108],
    "NDCG@20":   [0.0506, 0.0514, 0.0509, 0.0512, 0.0511],
}

# 例如 0.1142 / 0.1101：两个模型都使用 seed=11 时，各自的整体 Recall@20。
# 例如 0.0521 / 0.0506：同一次 seed=11 配对运行中，各自的整体 NDCG@20。
# @20 表示每位用户评测前 20 个推荐物品；列表长度 5 表示本例做了 5 次训练。
# 实际使用时，修改 seed_ids 和每个指标的两组结果，保持相同 seed 在相同位置。
# ===== 填完数字后，直接运行下面的代码 =====

assert result_ours.keys() == result_baseline.keys(), "两个模型的指标名称必须相同"
assert len(set(seed_ids)) == len(seed_ids), "每个训练 seed 在输入中只记录一次"
for metric in result_ours:
    ours_per_seed = np.array(result_ours[metric], dtype=float)
    baseline_per_seed = np.array(result_baseline[metric], dtype=float)
    assert len(seed_ids) == len(ours_per_seed) == len(baseline_per_seed) and len(seed_ids) >= 2, "seed 编号和两组运行结果必须一一对应，至少两次配对运行"

    # two-sided：检验是否有差异；greater：检验 ours 是否大于 baseline。
    if np.array_equal(ours_per_seed, baseline_per_seed):
        t_stat, p_value = 0.0, 1.0
    else:
        t_stat, p_value = stats.ttest_rel(ours_per_seed, baseline_per_seed, alternative="two-sided")

    print(f"\n{metric}（{len(seed_ids)} 次配对运行；@20 表示前 20 个推荐物品）")
    print("每行是一对相同训练 seed 下的整体测试指标：")
    print(f"{'seed':<8} {'Ours':>12} {'Baseline':>12}")
    for seed, ours_value, baseline_value in zip(seed_ids, ours_per_seed, baseline_per_seed):
        print(f"{seed:<8} {ours_value:>12.6f} {baseline_value:>12.6f}")
    print(f"Ours 跨 seed Mean ± Std:     {ours_per_seed.mean():.6f} ± {ours_per_seed.std(ddof=1):.6f}")
    print(f"Baseline 跨 seed Mean ± Std: {baseline_per_seed.mean():.6f} ± {baseline_per_seed.std(ddof=1):.6f}")
    print(f"跨 seed 均值差: {ours_per_seed.mean() - baseline_per_seed.mean():+.6f}")
    print(f"t={t_stat:.6g}, p={p_value:.6g}")
    print("存在显著差异（p < 0.05）" if p_value < 0.05 else "未达到显著差异（p >= 0.05）")
