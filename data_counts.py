"""Αριθμοί για την ενότητα 3.1 της αναφοράς (Δεδομένα)."""
import pandas as pd

stats = pd.read_csv("stats.csv")
print("Ολόκληρο το dataset (stats.csv):")
print(f"  διαβουλεύσεις: {len(stats)} · σχόλια: {stats['comments'].sum()}\n")

f = pd.read_parquet("data/final_comments.parquet")
f["consultation_id"] = f["consultation_id"].astype(str)
u = f[~f["short"]].drop_duplicates(["consultation_id", "norm"])

print("Στην εφαρμογή (3 διαβουλεύσεις):")
print(f"  σχόλια: {len(f)}")
print(f"  πολύ σύντομα (<20 χαρακτήρες μετά τον καθαρισμό): {f['short'].sum()}")
print(f"  σχόλια με περισσότερα από ένα αντίγραφα: {(f['dup_count'] > 1).sum()} "
      f"({(f['dup_count'] > 1).mean() * 100:.0f}%)")
print(f"  μοναδικά κείμενα (χωρίς τα σύντομα): {len(u)}\n")

t = f.groupby("consultation_id").agg(
    σχόλια=("norm", "size"),
    σύντομα=("short", "sum"),
    με_αντίγραφα=("dup_count", lambda s: (s > 1).sum()),
)
t["μοναδικά"] = u.groupby("consultation_id").size()
print(t)

print("\nΤελικές ετικέτες (όλα τα σχόλια):")
print(f["stance"].value_counts())
print(f["has_proposal"].value_counts())