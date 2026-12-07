"""Αξιολόγηση ομάδων: 5 ομάδες (2 από τη διαβούλευση 8, 2 από τη 13, 1 από τη 11), 10 σχόλια ανά ομάδα.
Τα σχόλια δεν ανήκουν στο δείγμα που διάβασε το Gemini για να γράψει τη σύνοψη της ομάδας."""
import random

import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font
from openpyxl.worksheet.datavalidation import DataValidation

SUMMARY_SAMPLE = 14                  # όπως στο summarize.py
PICK = {"8": 2, "13": 2, "11": 1}    # ομάδες ανά διαβούλευση


def clean(t, n=2500):
    return " ".join(str(t).split())[:n]


cl = pd.read_parquet("data/clustered_comments.parquet")
cl["consultation_id"] = cl["consultation_id"].astype(str)
cl = cl[cl["cluster"] >= 0]
summ = pd.read_csv("data/cluster_summaries.csv", dtype={"consultation_id": str})
summ = summ.set_index(["consultation_id", "cluster"])

# Τα σχόλια κάθε ομάδας, χωρίς όσα χρησιμοποιήθηκαν για τη σύνοψη
pool = {}
for (cid, c), g in cl.groupby(["consultation_id", "cluster"]):
    uniq = g.drop_duplicates("norm")
    used = uniq.sample(min(SUMMARY_SAMPLE, len(uniq)), random_state=1)
    pool[(cid, int(c))] = uniq.drop(used.index)

rng = random.Random(5)
chosen = []
for cid, k in PICK.items():
    cands = sorted(key for key, r in pool.items() if key[0] == cid and len(r) >= 20)
    chosen += rng.sample(cands, k)
rng.shuffle(chosen)

wb = Workbook()
wb.remove(wb.active)
key_rows = []
for n, (cid, c) in enumerate(chosen, 1):
    info = summ.loc[(cid, c)]
    ws = wb.create_sheet(f"Ομάδα {n}")
    ws["A1"] = f"Ομάδα {n} · διαβούλευση {cid}, ομάδα {c} ({int(info['n_comments'])} σχόλια)"
    ws["A1"].font = Font(bold=True, size=12)
    ws["A2"] = "Τίτλος: " + str(info["title"])
    ws["A3"] = "Σύνοψη: " + str(info["summary"])
    ws["A4"] = ("Ναι: το σχόλιο ταιριάζει στον τίτλο και τη σύνοψη · Μερικώς: αγγίζει το θέμα, αλλά το κύριο "
                "επιχείρημά του είναι άλλο · Όχι: δεν ταιριάζει")
    for r in (2, 3, 4):
        ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=3)
        ws.cell(r, 1).alignment = Alignment(wrap_text=True, vertical="top")
    ws.row_dimensions[2].height = 32
    ws.row_dimensions[3].height = 64
    ws.row_dimensions[4].height = 32
    ws["A5"], ws["B5"], ws["C5"] = "id", "Σχόλιο", "Ταιριάζει στον τίτλο και τη σύνοψη;"
    for col in "ABC":
        ws[f"{col}5"].font = Font(bold=True)
    sample = pool[(cid, c)].sample(10, random_state=3)
    for i, (idx, row) in enumerate(sample.iterrows(), 1):
        ws.cell(5 + i, 1, i)
        ws.cell(5 + i, 2, clean(row["content"])).alignment = Alignment(wrap_text=True, vertical="top")
        key_rows.append({"sheet": ws.title, "consultation_id": cid, "cluster": c, "id": i,
                         "comment_row_id": row["comment_row_id"]})
    ws["A17"] = "Η ομάδα έχει δικό της επιχείρημα ή λέει το ίδιο με άλλη ομάδα; (δες το φύλλο «Όλες οι ομάδες»)"
    ws["A18"] = "Αν λέει το ίδιο: με ποια ομάδα (αριθμός ή τίτλος);"
    for r in (17, 18):
        ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=2)
        ws.cell(r, 1).font = Font(bold=True)
    dv1 = DataValidation(type="list", formula1='"Ναι,Μερικώς,Όχι"', allow_blank=True)
    dv2 = DataValidation(type="list", formula1='"Δικό της,Ίδιο με άλλη ομάδα"', allow_blank=True)
    ws.add_data_validation(dv1)
    ws.add_data_validation(dv2)
    dv1.add("C6:C15")
    dv2.add("C17")
    ws.column_dimensions["A"].width = 8
    ws.column_dimensions["B"].width = 110
    ws.column_dimensions["C"].width = 34

wa = wb.create_sheet("Όλες οι ομάδες")
wa.append(["Διαβούλευση", "Ομάδα", "Σχόλια", "Τίτλος"])
for _, r in summ.reset_index().sort_values(["consultation_id", "cluster"]).iterrows():
    wa.append([r["consultation_id"], int(r["cluster"]), int(r["n_comments"]), r["title"]])
wa.column_dimensions["D"].width = 100

wb.save("data/eval4_clusters.xlsx")
pd.DataFrame(key_rows).to_csv("data/eval4_clusters_key.csv", index=False)
print("Ομάδες που επιλέχθηκαν (διαβούλευση, ομάδα):", chosen)
print("Δημιουργήθηκε το data/eval4_clusters.xlsx")