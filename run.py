import duckdb
con = duckdb.connect()
con.execute(open('clean.sql').read())
out = ['# Answer table']
for block in open('questions.sql').read().split('-- Q')[1:]:
    title, sql = block.split('\n', 1)
    df = con.sql(sql.strip().rstrip(';')).df()
    out.append(f"\n## Q{title}\n\n```\n{df.to_string(index=False)}\n```\n\n```sql\n{sql.strip()}\n```")
open('answers.md', 'w').write('\n'.join(out))
for t in ['orders', 'store_nights']:
    con.execute(f"COPY {t} TO 'app_data/{t}.parquet' (FORMAT parquet, COMPRESSION zstd)")
con.execute("COPY (SELECT a.*, c.city FROM assignment a JOIN read_csv('data/customers.csv') c USING (customer_id)) TO 'app_data/assignment.parquet'")
