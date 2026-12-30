"""Runs every query in funnel.sql (or interview_queries.sql) and saves summary tables (aggregates only) to 06_Dashboard/summary/.
Usage: python run_funnel.py <db> <sql file> <output dir>"""
import sys, re, duckdb, pathlib
db, sqlf, out = sys.argv[1], sys.argv[2], pathlib.Path(sys.argv[3]); out.mkdir(parents=True, exist_ok=True)
con = duckdb.connect(db, read_only=True)
blocks = re.split(r'-- ([FQ]\d+)\.? ', open(sqlf).read())[1:]
for tag, body in zip(blocks[0::2], blocks[1::2]):
    q = "\n".join(l for l in body.splitlines()[1:] if not l.lstrip().startswith("--")).strip().rstrip(';')
    df = con.execute(q).df()
    df.to_csv(out / f"{tag}.csv", index=False)
    print(f"== {tag} ==\n{df.to_string(index=False)}\n")
