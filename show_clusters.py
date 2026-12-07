import pandas as pd

s = pd.read_csv("data/cluster_summaries.csv", dtype={"consultation_id": str})
with open("data/clusters_overview.txt", "w", encoding="utf-8") as f:
    for cid, g in s.sort_values(["consultation_id", "cluster"]).groupby("consultation_id"):
        f.write(f"\n===== Διαβούλευση {cid} =====\n")
        for r in g.itertuples():
            f.write(f"\nΟμάδα {r.cluster} ({r.n_comments} σχόλια): {r.title}\n   {r.summary}\n")
print("Γράφτηκε το data/clusters_overview.txt")