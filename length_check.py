import pandas as pd

f = pd.read_parquet("data/final_comments.parquet")
f["consultation_id"] = f["consultation_id"].astype(str)
u = f[~f["short"]].drop_duplicates(["consultation_id", "norm"]).copy()
u["len"] = u["content"].astype(str).map(lambda t: len(" ".join(t.split())))
print("Μοναδικά σχόλια:", len(u))
for n in (600, 1000, 2500):
    print(f"  πάνω από {n} χαρακτήρες: {(u['len'] > n).sum()} ({(u['len'] > n).mean() * 100:.0f}%)")

r = pd.read_csv("data/evaluation3_results.csv")
s = pd.read_excel("data/eval3_sample.xlsx")[["id", "content"]]
m = r.merge(s, on="id")
m["long"] = m["content"].astype(str).map(lambda t: len(" ".join(t.split()))) > 1000
m["ok_stance"] = m["v4_stance"] == m["στάση"]
m["ok_prop"] = m["v4_proposal"] == m["πρόταση"]
print(m.groupby("long")[["ok_stance", "ok_prop"]].agg(["mean", "size"]).round(2))