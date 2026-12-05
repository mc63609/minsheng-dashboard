"""生成脱敏版数据集：剔除留言全文、答复原文与原文链接，仅保留结构化字段与聚合统计。

用法：
    python tools/anonymize.py <原始数据目录> <输出目录>

原始数据目录需包含：
    public/data/dashboard.json
    data/handover/03_统计结果/*.csv
    data/handover/03_统计结果/*.xlsx
"""
import json
import os
import sys

import pandas as pd

# 含原文 / 可回溯到原帖的字段，一律剔除
DROP_FIELDS = ("content_original", "reply_original", "source_url", "model_text")

# xlsx 中含逐条明细的 sheet，不进入公开版本
DROP_SHEETS = ("留言主题明细", "全量情感试验")


def clean_dashboard(src_json, dst_json):
    with open(src_json, encoding="utf-8") as fh:
        data = json.load(fh)

    docs = data.get("documents", [])
    kept = []
    for rec in docs:
        kept.append({k: v for k, v in rec.items() if k not in DROP_FIELDS})
    data["documents"] = kept

    data.setdefault("meta", {})
    data["meta"]["anonymized"] = True
    data["meta"]["anonymized_note"] = (
        "逐条留言的正文、答复原文与原文链接已剔除，仅保留主题标签、城市、"
        "时间、办理状态与办理时长等结构化字段，用于看板筛选与统计。"
    )

    os.makedirs(os.path.dirname(dst_json), exist_ok=True)
    with open(dst_json, "w", encoding="utf-8") as fh:
        json.dump(data, fh, ensure_ascii=False, separators=(",", ":"))
    return len(kept)


def clean_csv(src_dir, dst_dir):
    os.makedirs(dst_dir, exist_ok=True)
    report = []
    for name in sorted(os.listdir(src_dir)):
        if not name.endswith(".csv"):
            continue
        df = pd.read_csv(os.path.join(src_dir, name))
        dropped = [c for c in df.columns if c in DROP_FIELDS]
        if dropped:
            df = df.drop(columns=dropped)
        df.to_csv(os.path.join(dst_dir, name), index=False, encoding="utf-8-sig")
        report.append((name, df.shape, dropped))
    return report


def clean_xlsx(src_path, dst_path):
    sheets = pd.read_excel(src_path, sheet_name=None)
    kept = {k: v for k, v in sheets.items() if k not in DROP_SHEETS}
    with pd.ExcelWriter(dst_path, engine="openpyxl") as writer:
        for name, df in kept.items():
            df.to_excel(writer, sheet_name=name, index=False)
    return list(sheets.keys()), list(kept.keys())


def main():
    src = sys.argv[1] if len(sys.argv) > 1 else "."
    dst = sys.argv[2] if len(sys.argv) > 2 else "."

    n = clean_dashboard(
        os.path.join(src, "public/data/dashboard.json"),
        os.path.join(dst, "public/data/dashboard.json"),
    )
    print(f"dashboard.json: 保留 {n} 条结构化记录")

    rows = clean_csv(
        os.path.join(src, "data/handover/03_统计结果"),
        os.path.join(dst, "data/aggregate"),
    )
    for name, shape, dropped in rows:
        flag = f"  <- 删除 {dropped}" if dropped else ""
        print(f"  {name:52s} {shape}{flag}")

    xlsx = os.path.join(src, "data/handover/03_统计结果/民生诉求分析结果汇总.xlsx")
    if os.path.exists(xlsx):
        all_sheets, kept_sheets = clean_xlsx(
            xlsx, os.path.join(dst, "data/aggregate/民生诉求分析结果汇总.xlsx")
        )
        print(f"xlsx: {len(all_sheets)} -> {len(kept_sheets)} sheets")
        print(f"  剔除: {[s for s in all_sheets if s not in kept_sheets]}")


if __name__ == "__main__":
    main()
