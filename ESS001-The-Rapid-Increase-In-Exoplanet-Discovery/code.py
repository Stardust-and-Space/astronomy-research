import pandas as pd
import matplotlib.pyplot as plt

url = ("https://exoplanetarchive.ipac.caltech.edu/TAP/sync?"
       "query=select+pl_name,disc_year,discoverymethod+from+pscomppars&format=csv")
df = pd.read_csv(url)
df.to_csv("exoplanets_raw.csv", index=False)  

# Chart 1: planets discovered per year
per_year = df.groupby("disc_year").size()
per_year.plot(kind="bar", figsize=(10, 4), title="Confirmed exoplanets by discovery year")
plt.ylabel("Planets"); plt.tight_layout(); plt.savefig("fig1_per_year.png", dpi=200)

# Chart 2: split by method (stacked)
by_method = df.groupby(["disc_year", "discoverymethod"]).size().unstack(fill_value=0)
by_method.plot(kind="bar", stacked=True, figsize=(11, 5))
plt.ylabel("Planets"); plt.tight_layout(); plt.savefig("fig2_by_method.png", dpi=200)

print(df["discoverymethod"].value_counts()) 