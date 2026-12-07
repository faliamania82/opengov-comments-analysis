"""Ανάλυση λαθών της v4 στο τρίτο δείγμα. Γράφει στο data/error_analysis3.txt."""
import pandas as pd

r = pd.read_csv("data/evaluation3_results.csv")
s = pd.read_excel("data/eval3_sample.xlsx")[["id", "content"]]
m = r.merge(s, on="id")


def block(df, title, f):
    f.write(f"\n===== {title}: {len(df)} σχόλια =====\n")
    for x in df.itertuples():
        text = " ".join(str(x.content).split())[:2500]
        f.write(f"\n#{x.id}  εγώ: {x.στάση} / πρόταση {x.πρόταση}  |  v4: {x.v4_stance} / πρόταση {x.v4_proposal}\n{text}\n")


with open("data/error_analysis3.txt", "w", encoding="utf-8") as f:
    block(m[(m["v4_stance"] == "κατά") & (m["στάση"] != "κατά")], "v4 «κατά», εγώ όχι", f)
    block(m[(m["v4_stance"] != "κατά") & (m["στάση"] == "κατά")], "εγώ «κατά», v4 όχι", f)
    block(m[m["v4_proposal"] != m["πρόταση"]], "διαφωνία στην πρόταση", f)
print("Γράφτηκε το data/error_analysis3.txt")