"""用户级配对 Bootstrap 示例：比较两个模型的 NDCG@20。

场景：两个模型已经在训练 seed=11 下训练并评测完毕。
输入：同一测试集的 10 个用户，每位用户各有一个 Ours 的 NDCG@20
      和一个 Baseline 的 NDCG@20。以下数字均为演示数据。
NDCG@20：衡量给某位用户推荐的前 20 个物品的排序质量，通常取值 0~1，越大越好。
u1~u10：10 位不同测试用户的代号；每个数字是一位用户的指标。
运行：在项目根目录执行 python simple/paired_bootstrap.py。

参考：https://github.com/amazon-science/RecArena/blob/main/src/rec_arena/experiments/bootstrap_analysis.py
采用该参考代码的 percentile 尾部近似 p 值。
"""

import numpy as np

# ===== 修改这里：填写两个模型在同一批测试用户上的逐用户 NDCG@20 =====
metric_name = "NDCG@20"
training_seed = 11  # 标记这批结果来自哪次训练；本脚本使用已经算好的指标。
user_ids = ["u1", "u2", "u3", "u4", "u5", "u6", "u7", "u8", "u9", "u10"]

# 用户顺序：             u1    u2    u3    u4    u5    u6    u7    u8    u9    u10
ours_ndcg20 = np.array([0.40, 0.10, 0.30, 0.00, 0.50, 0.20, 0.60, 0.30, 0.20, 0.40])
baseline_ndcg20 = np.array([0.30, 0.20, 0.25, 0.10, 0.40, 0.15, 0.50, 0.35, 0.10, 0.30])

# 第一对 0.40 / 0.30：同一位用户 u1 在两个模型下的 NDCG@20。
# 第二对 0.10 / 0.20：同一位用户 u2 在两个模型下的 NDCG@20，以此类推。
# @20 表示每位用户看前 20 个推荐物品；数组长度 10 表示本例有 10 位测试用户。
# 实际使用时，填写你的全部测试用户 ID 和对应指标，保持两组用户顺序一致。
# 这里需要逐用户指标，不能只填论文表格里的两个整体平均 NDCG@20。
# ===== 下面是配对重采样；两个模型每次抽取相同的用户 =====

n_users = len(user_ids)
assert n_users == len(ours_ndcg20) == len(baseline_ndcg20) and n_users >= 2, "用户 ID 和两组逐用户 NDCG@20 必须一一对应，至少两位用户"
assert len(set(user_ids)) == n_users, "输入的每位测试用户只出现一行；重复抽样在下面进行"
n_bootstrap = 10000
rng = np.random.default_rng(42)  # Bootstrap 抽样的随机种子，与训练 seed=11 分开。
boot_ours = np.empty(n_bootstrap)
boot_baseline = np.empty(n_bootstrap)

for i in range(n_bootstrap):
    # 有放回抽取 10 位用户：例如抽到 u3、u1、u3、u10……，u3 可以出现两次。
    # 两个模型使用相同的 indices，始终比较同一批被抽中的用户。
    indices = rng.integers(0, n_users, size=n_users)
    boot_ours[i] = ours_ndcg20[indices].mean()
    boot_baseline[i] = baseline_ndcg20[indices].mean()

observed = ours_ndcg20.mean() - baseline_ndcg20.mean()
boot_difference = boot_ours - boot_baseline
ci_low, ci_high = np.percentile(boot_difference, [2.5, 97.5])

# 与 RecArena 参考代码相同：统计差值落在 0 另一侧的比例，乘 2。
opposite_tail = (boot_difference <= 0).mean() if observed >= 0 else (boot_difference >= 0).mean()
p_value = min(1.0, 2 * opposite_tail)

print(f"指标: {metric_name}（前 20 个推荐物品的排序质量，越大越好）")
print(f"训练 seed: {training_seed}；测试用户数量: {n_users}")
print(f"\n{'用户':<8} {'Ours NDCG@20':>14} {'Baseline NDCG@20':>18}")
for user_id, ours_value, baseline_value in zip(user_ids, ours_ndcg20, baseline_ndcg20):
    print(f"{user_id:<8} {ours_value:>14.4f} {baseline_value:>18.4f}")
print(f"\nOurs 的用户平均 {metric_name}: {ours_ndcg20.mean():.6f}, 95% CI: {np.percentile(boot_ours, [2.5, 97.5])}")
print(f"Baseline 的用户平均 {metric_name}: {baseline_ndcg20.mean():.6f}, 95% CI: {np.percentile(boot_baseline, [2.5, 97.5])}")
print(f"用户平均 {metric_name} 的差值（Ours - Baseline）: {observed:+.6f}")
print(f"差值的 95% CI: [{ci_low:.6f}, {ci_high:.6f}]")
print(f"p（RecArena 百分位尾部近似）={p_value:.6g}")
print("存在显著差异（p < 0.05）" if p_value < 0.05 else "未达到显著差异（p >= 0.05）")
