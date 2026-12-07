"""Αποτελέσματα αξιολόγησης ομάδων από το data/eval4_clusters.xlsx."""
import pandas as pd
from openpyxl import load_workbook

wb = load_workbook("data/eval4_clusters.xlsx", data_only=True)
rows, groups = [], []
for ws in wb.worksheets:
    if not ws.title.startswith("Ομάδα "):
        continue
    ratings = [str(ws.cell(r, 3).value or "").strip() for r in range(6, 16)]
    for i, rt in enumerate(ratings, 1):
        rows.append({"φύλλο": ws.title, "id": i, "ταίριασμα": rt})
    groups.append({
        "φύλλο": ws.title,
        "τίτλος": str(ws["A2"].value).replace("Τίτλος: ", ""),
        "ναι": ratings.count("Ναι"), "μερικώς": ratings.count("Μερικώς"), "όχι": ratings.count("Όχι"),
        "δικό της / ίδιο": str(ws.cell(17, 3).value or "").strip(),
        "ίδιο με": str(ws.cell(18, 3).value or "").strip(),
    })

r = pd.DataFrame(rows)
g = pd.DataFrame(groups)
rated = r[r["ταίριασμα"].isin(["Ναι", "Μερικώς", "Όχι"])]
n = len(rated)
print(f"Βαθμολογημένα σχόλια: {n} από {len(r)}\n")
print(g.to_string(index=False))
if n:
    for lab in ["Ναι", "Μερικώς", "Όχι"]:
        k = (rated["ταίριασμα"] == lab).sum()
        print(f"\n{lab}: {k}/{n} ({k / n * 100:.0f}%)", end="")
    print()
print("Ομάδες με δικό τους επιχείρημα:", (g["δικό της / ίδιο"] == "Δικό της").sum(), "από", len(g))
r.to_csv("data/evaluation_clusters_results.csv", index=False)
g.to_csv("data/evaluation_clusters_groups.csv", index=False)
print("\nΑποθηκεύτηκαν τα data/evaluation_clusters_results.csv και evaluation_clusters_groups.csv")