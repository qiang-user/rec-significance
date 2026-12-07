"""Query 级随机化检验示例：比较两个检索模型的 NDCG@20。

场景：固定训练 seed=11 的两个模型，在同一测试集的 10 个查询上完成评测。
NDCG@20：衡量某个查询前 20 条检索结果的排序质量，通常取值 0~1，越大越好。
q1~q10：10 个不同测试查询的编号。例如 q1 可以是“无线耳机”的搜索查询，
        q2 可以是“跑步鞋”的搜索查询；同一查询在两个模型下各有一个 NDCG@20。
下面的数组保存已经算好的逐查询指标，数字均为演示数据。
运行：在项目根目录执行 python simple/randomization_test.py。

参考：https://github.com/NEUIR/Statistical-significance
"""

import numpy as np

# ===== 修改这里：填写两个模型对同一批测试查询的逐查询 NDCG@20 =====
metric_name = "NDCG@20"
training_seed = 11  # 这批结果来自哪次模型训练；不是下面标签交换使用的随机种子。
query_ids = ["q1", "q2", "q3", "q4", "q5", "q6", "q7", "q8", "q9", "q10"]

# 查询顺序：             q1    q2    q3    q4    q5    q6    q7    q8    q9    q10
ours_ndcg20 = np.array([0.40, 0.10, 0.30, 0.00, 0.50, 0.20, 0.60, 0.30, 0.20, 0.40])
baseline_ndcg20 = np.array([0.30, 0.20, 0.25, 0.10, 0.40, 0.15, 0.50, 0.35, 0.10, 0.30])

# 第一对 0.40 / 0.30：两个模型对同一个测试查询 q1 的 NDCG@20。
# @20 是检索结果的截断位置；数组长度 10 表示本例有 10 个测试查询。
# 实际使用时，填写你的全部测试查询 ID 和对应指标，保持两组顺序一致。
# 需要逐查询指标；只有两个模型的整体平均 NDCG@20，无法进行这项配对检验。
# ===== 下面是检验过程，不需要模型训练代码 =====

n_queries = len(query_ids)
assert n_queries == len(ours_ndcg20) == len(baseline_ndcg20) and n_queries >= 2, "查询 ID 和两组逐查询 NDCG@20 必须一一对应，至少两个查询"
assert len(set(query_ids)) == n_queries, "输入的每个测试查询只记录一次"
n_randomizations = 10000
rng = np.random.default_rng(42)  # 随机化检验的分析种子，与训练 seed=11 分开。
difference = ours_ndcg20 - baseline_ndcg20
observed = difference.mean()
count = 0
tolerance = 100 * np.finfo(float).eps * np.max(np.abs(difference))

for _ in range(n_randomizations):
    # 每个 Query 独立决定是否交换两个模型的得分，等价于差值乘以 +1 或 -1。
    # 例如 q1 的 0.40 / 0.30 交换后变成 0.30 / 0.40，始终属于同一个 q1。
    signs = rng.choice([-1, 1], size=len(difference))
    random_difference = (difference * signs).mean()
    if abs(random_difference) >= abs(observed) - tolerance:
        count += 1

# 双侧检验；+1 修正避免有限次随机试验给出 p=0。
p_value = (count + 1) / (n_randomizations + 1)
print(f"指标: {metric_name}（前 20 条检索结果的排序质量，越大越好）")
print(f"训练 seed: {training_seed}；测试 Query 数量: {n_queries}")
print(f"\n{'Query':<8} {'Ours NDCG@20':>14} {'Baseline NDCG@20':>18}")
for query_id, ours_value, baseline_value in zip(query_ids, ours_ndcg20, baseline_ndcg20):
    print(f"{query_id:<8} {ours_value:>14.4f} {baseline_value:>18.4f}")
print(f"\nOurs 的查询平均 {metric_name}: {ours_ndcg20.mean():.6f}")
print(f"Baseline 的查询平均 {metric_name}: {baseline_ndcg20.mean():.6f}")
print(f"查询平均 {metric_name} 的差值（Ours - Baseline）: {observed:+.6f}, p={p_value:.6g}")
print("存在显著差异（p < 0.05）" if p_value < 0.05 else "未达到显著差异（p >= 0.05）")
