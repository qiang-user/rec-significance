"""用户级配对 t-test / Wilcoxon 示例：比较两个推荐模型的 NDCG@20。

场景：两个模型已经在训练 seed=11 下完成训练，在相同的 10 位测试用户上评测。
NDCG@20：衡量每位用户前 20 个推荐物品的排序质量，通常取值 0~1，越大越好。
u1~u10：10 位不同测试用户的代号；两个模型在同一位用户上各有一个 NDCG@20。
每个数字是单个用户的指标，下面均为演示数据。与 Bootstrap 示例使用相同数据。
运行：在项目根目录执行 python simple/user_ttest_wilcoxon.py。

参考：https://github.com/ArnavB11/recommender-systems/blob/main/significance_test.py
"""

import numpy as np
from scipy import stats

# ===== 修改这里：填写固定一次训练后、两个模型的逐用户 NDCG@20 =====
metric_name = "NDCG@20"
training_seed = 11  # 标记这批结果来自哪次训练；这两种检验不需要再训练模型。
user_ids = ["u1", "u2", "u3", "u4", "u5", "u6", "u7", "u8", "u9", "u10"]

# 用户顺序：             u1    u2    u3    u4    u5    u6    u7    u8    u9    u10
ours_ndcg20 = np.array([0.40, 0.10, 0.30, 0.00, 0.50, 0.20, 0.60, 0.30, 0.20, 0.40])
baseline_ndcg20 = np.array([0.30, 0.20, 0.25, 0.10, 0.40, 0.15, 0.50, 0.35, 0.10, 0.30])

# 第一对 0.40 / 0.30：同一位用户 u1 在两个模型下的 NDCG@20。
# @20 表示评测每位用户的前 20 个推荐物品；数组长度 10 表示 10 位测试用户。
# 实际使用时，替换为你的全部测试用户及其指标，两组用户数量和顺序必须一致。
# ===== 下面直接调用 SciPy，默认双侧检验 =====

n_users = len(user_ids)
assert n_users == len(ours_ndcg20) == len(baseline_ndcg20) and n_users >= 2, "用户 ID 和两组逐用户 NDCG@20 必须一一对应，至少两位用户"
assert len(set(user_ids)) == n_users, "输入的每位测试用户只记录一次"
if np.array_equal(ours_ndcg20, baseline_ndcg20):
    t_stat, t_p = 0.0, 1.0
else:
    t_stat, t_p = stats.ttest_rel(ours_ndcg20, baseline_ndcg20, alternative="two-sided")

# 演示数字精度是小数点后两位，先舍入差值，避免浮点误差改变并列秩。
# 换成实际数据时，应根据你的指标精度调整；也可去掉 np.round。
difference = np.round(ours_ndcg20 - baseline_ndcg20, decimals=8)
if np.all(difference == 0):
    w_stat, w_p = 0.0, 1.0
else:
    w_stat, w_p = stats.wilcoxon(difference, alternative="two-sided")

print(f"指标: {metric_name}（前 20 个推荐物品的排序质量，越大越好）")
print(f"训练 seed: {training_seed}；测试用户数量: {n_users}")
print(f"\n{'用户':<8} {'Ours NDCG@20':>14} {'Baseline NDCG@20':>18}")
for user_id, ours_value, baseline_value in zip(user_ids, ours_ndcg20, baseline_ndcg20):
    print(f"{user_id:<8} {ours_value:>14.4f} {baseline_value:>18.4f}")
print(f"\nOurs 的用户平均 {metric_name}: {ours_ndcg20.mean():.6f}")
print(f"Baseline 的用户平均 {metric_name}: {baseline_ndcg20.mean():.6f}")
print(f"用户平均 {metric_name} 的差值（Ours - Baseline）: {ours_ndcg20.mean() - baseline_ndcg20.mean():+.6f}")
print(f"Paired t-test: t={t_stat:.6g}, p={t_p:.6g}")
print(f"Wilcoxon:     W={w_stat:.6g}, p={w_p:.6g}")
print("t-test: " + ("存在显著差异" if t_p < 0.05 else "未达到显著差异"))
print("Wilcoxon: " + ("存在显著差异" if w_p < 0.05 else "未达到显著差异"))
