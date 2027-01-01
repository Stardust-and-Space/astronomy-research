"""ESS007 analysis. Requires: pip install pyongc==1.2.2 matplotlib"""
import csv, glob, math, os, sqlite3
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pyongc

db = glob.glob(os.path.dirname(pyongc.__file__) + "/**/*.db", recursive=True)[0]
con = sqlite3.connect(db)
q = """select name,type,dec,vmag,messier,commonnames from objects
       where vmag is not null and dec is not null
       and type not in ('*','**','*Ass','Dup','NonEx','Other','Nova')"""
rows = [(n, t, math.degrees(d), v, m, c) for n, t, d, v, m, c in con.execute(q) if v <= 6]
limit = 48.86 - 90  # never rises at Paris

with open("bright_objects.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["name", "type", "dec_deg", "vmag", "messier", "common_names"])
    w.writerows(sorted(rows, key=lambda r: r[3]))

print(len(rows), sum(bool(r[4]) for r in rows), sum(r[2] < 0 for r in rows), sum(r[2] < limit for r in rows))

plt.figure(figsize=(6.5, 4))
for flag, label, mk in ((True, "Messier object", "o"), (False, "Not in Messier's list", "x")):
    s = [r for r in rows if bool(r[4]) == flag]
    plt.scatter([r[2] for r in s], [r[3] for r in s], marker=mk, label=label)
plt.axvline(limit, ls="--", c="k", lw=1)
plt.text(limit - 1, 1.2, "never rises\nat Paris", ha="right", fontsize=9)
plt.gca().invert_yaxis()
plt.xlim(-90, 90); plt.xlabel("Declination (degrees)"); plt.ylabel("V magnitude (brighter is higher)")
plt.legend(fontsize=9); plt.tight_layout(); plt.savefig("figure1.png", dpi=200); plt.close()

bands = [(-90, limit), (limit, 0), (0, 90)]
m = [sum(a <= r[2] < b and bool(r[4]) for r in rows) for a, b in bands]
o = [sum(a <= r[2] < b and not r[4] for r in rows) for a, b in bands]
x = ["Never rises at Paris", "South, rises at Paris", "North of equator"]
plt.figure(figsize=(6.5, 3.6))
plt.bar(x, m, label="Messier object"); plt.bar(x, o, bottom=m, label="Not in Messier's list")
plt.ylabel("Objects with V of 6 or brighter"); plt.legend(fontsize=9)
plt.tight_layout(); plt.savefig("figure2.png", dpi=200)
print(x, m, o)
