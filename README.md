# SkillOpt 验证集复现实验

在 OfficeQA 和 ALFWorld 上固定训练样本、模型和最终评测样本，替换 SkillOpt 用于接受补丁和挑选最佳 skill 的验证集。我们补测了 No skill 和 Initial skill，用来衡量优化相对于起始版本的增益。

## 共同测试集结果

| Benchmark | Test N | Condition | Hard | Soft | Best 产生轮次 | 与 Initial 完全相同 |
| --- | ---: | --- | ---: | ---: | --- | --- |
| OfficeQA | 125 | No skill | 38.40% | 40.60% | — | — |
| OfficeQA | 125 | Initial skill¹ | 44.80% | 45.73% | — | 基准 |
| OfficeQA | 125 | Best skill 1 (original)² | 41.60% | 43.20% | 3/4（step 5） | 否 |
| OfficeQA | 125 | Best skill 2 (seed42) | **47.20%** | **47.20%** | 4/4（step 7） | 否 |
| OfficeQA | 125 | Best skill 3 (seed43) | 44.80% | 45.15% | **0/4（step 0）** | **是** |
| ALFWorld | 134 | No skill | 71.64% | 71.64% | — | — |
| ALFWorld | 134 | Initial skill¹ | 82.84% | 82.84% | — | 基准 |
| ALFWorld | 134 | Best skill 1 (original)² | 82.84% | 82.84% | 1/4（step 1） | 否 |
| ALFWorld | 134 | Best skill 2 (seed42) | 82.84% | 82.84% | **0/4（step 0）** | **是** |
| ALFWorld | 134 | Best skill 3 (seed43) | **84.33%** | **84.33%** | 1/4（step 1） | 否 |

¹ **Initial skill 是我们补测的对照。** SkillOpt 论文主表没有单列「直接评测优化前的起始 skill」这一组。这六组优化都从仓库提供的 `initial.md` 出发，归档为 `skill_v0000.md`。每个常规优化步在当时的 current skill 上应用新增、替换或删除等文本 patch，形成候选版本。通过验证门槛的更新可以成为下一步的起点。实验也启用了每个 epoch 结束时的 slow update，两类更新都从这份初始文本逐步演化。 [SkillOpt 方法 §3.4–3.6 与主结果 Table 1](https://arxiv.org/html/2605.23904v2)

² **Original 使用 SkillOpt 官方划分的验证集。** 表中分数来自我们用 Qwen3.8-27B 在共同测试集上的独立评测。Best 产生轮次按 `best_step` 映射到 epoch，`0/4` 表示四轮结束后最佳快照仍是起始版本。文件一致性按字节核对，测试分数按独立运行统计。 [逐样本记录和快照索引](raw/test_metrics.json)

## 实验设置

| Benchmark | 固定训练集 | 每组验证集 | 共同测试集 | 优化预算 |
| --- | ---: | ---: | --- | --- |
| OfficeQA | 50 | 24 | 三版 test 的交集，共 125 个 UID | 4 epochs，每轮 2 步 |
| ALFWorld | 39 | 18 | 官方 `valid_unseen` 的 134 局 | 4 epochs，每轮 1 步 |

- **模型与执行方式**。目标模型和优化模型都用本地 vLLM 部署的 `Qwen/Qwen3.8-27B`，走 SkillOpt 的 direct chat。OfficeQA 使用本地文档工具和预先解析的 oracle 来源页。ALFWorld 使用 TextWorld 文本环境。
- **验证集替换**。OfficeQA 从原始测试题中抽取新的验证题，再用三版测试集的交集评测全部五种条件。ALFWorld 从 `valid_seen` 抽取验证局，沿用原始训练和测试游戏。seed42 与 seed43 指的是两版验证集，六组优化运行的训练 seed 都是 42。 [OfficeQA 划分](splits/officeqa.json) · [ALFWorld 划分](splits/alfworld.json)
- **验证与测试**。训练轨迹为 patch 提供依据，常规验证门槛要求候选严格提高分数。同一基准的五种条件各自执行一次共同测试，用各自的逐样本结果汇总 Hard 和 Soft。

## 两个值得追踪的结果

1. **初始 skill 提供了大部分测得的提升。** 相对 No skill，Initial skill 的 Hard 在 OfficeQA 提高 6.40 个百分点，在 ALFWorld 提高 11.20 个百分点。三个优化结果里，Hard 最高的版本相对 Initial skill 分别多做对 3/125 和 2/134。OfficeQA 的 original best 在测试上比 Initial skill 少做对 4 道。
2. **最佳版本停在第 0 步，有两种不同的情况。** ALFWorld seed42 的初始验证分是 17/18，前三个候选是 15/18、14/18、14/18，第 4 步没有可应用的 patch。第 4 轮 slow update 把 current 改为 13/18，best 仍是初始快照。OfficeQA seed43 的起点为 10/24，后续八个候选只有 6–9/24，同样没有替换 best。 [ALFWorld seed42 运行状态](raw/skillopt-runs/alfworld_qwen38_27b_new_val_20261210_123424/runtime_state.json) · [OfficeQA seed43 优化历史](raw/skillopt-runs/officeqa_qwen38_27b_new_val_seed43_20261210_130413/history.json)

相同的 skill 文本在独立评测中也会改变逐题结果。OfficeQA seed43 和 Initial skill 各做对 56 题，其中各有 10 题只被一方做对。ALFWorld seed42 和 Initial skill 各成功 111 局，其中各有 7 局只被一方完成。每组条件只评测了一次，目前 2–3 个样本的变化还需要重复运行来估计波动。我们观察到的是这两个任务和这一模型配置下的选版敏感性。 [公开评测记录](raw/test_metrics.json)

## 仓库内容与复跑

- [`raw/test_metrics.json`](raw/test_metrics.json) 为十组测试的汇总与索引，可定位逐样本评分、skill 快照和 SHA-256。
- [`raw/skillopt-runs/`](raw/skillopt-runs/) 沿用原运行目录名，包含六组优化的筛选记录和十组测试的逐样本分数。公开版保留 UID 或游戏路径及评分，完整轨迹、题目、答案、任务提示词和原始配置保存在本地的 `raw/full/skillopt-runs/`。
- [`splits/`](splits/) 保存观察到的训练、验证与共同测试任务 ID。 [`scripts/`](scripts/) 保存三份实际使用的评测入口和一个划分重建脚本。

下载 [SkillOpt](https://github.com/microsoft/SkillOpt) 并按官方说明准备 OfficeQA、ALFWorld 和 Python 环境。OfficeQA 数据请从 [官方数据页](https://huggingface.co/datasets/databricks/officeqa) 获取。在 SkillOpt 根目录、已激活其环境的终端中运行下列 Bash 命令。评测脚本默认连接 `http://127.0.0.1:18080/v1` 上的 `Qwen/Qwen3.8-27B`。

```bash
audit=/path/to/skillopt-validation-audit
work="$PWD/audit-output"
mkdir -p "$work"
python "$audit/scripts/materialize_splits.py" "$work/splits"

raw="$audit/raw/skillopt-runs"
python "$audit/scripts/skillopt_eval_six.py" --splits-root "$work/splits" \
  --out-root "$work/eval_six" --jobs 2 \
  --officeqa "$raw/officeqa_qwen38_27b_local_20261209_141407/best_skill.md" \
    "$raw/officeqa_qwen38_27b_new_val_20261210_010510/best_skill.md" \
    "$raw/officeqa_qwen38_27b_new_val_seed43_20261210_130413/best_skill.md" \
  --alfworld "$raw/alfworld_qwen38_27b_local_20261209_141720/best_skill.md" \
    "$raw/alfworld_qwen38_27b_new_val_20261210_123424/best_skill.md" \
    "$raw/alfworld_qwen38_27b_new_val_seed43_20261211_010636/best_skill.md"

python "$audit/scripts/skillopt_eval_empty.py" --reference-run "$work/eval_six" --jobs 2
python "$audit/scripts/skillopt_eval_initial.py" --reference-run "$work/eval_six" --jobs 2
```

建议用 `--dry-run` 检查路径和数量。Initial skill 脚本默认取上游当前 checkout 中的 `initial.md`，复测前可与归档的 `skill_v0000.md` 核对。上游代码、模型服务或推理设置发生变化时，分数可能随之变化。

上游 SkillOpt 初始 skill 及其衍生版本附有 [Microsoft 的 MIT 许可](raw/SKILLOPT-LICENSE)。
