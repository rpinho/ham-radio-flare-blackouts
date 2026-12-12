"""Unpack the Zenodo file wspr_agg.parquet (all events; rows of path class 'X' omitted, since no analysis uses them)
into data/wspr/<event_id>.parquet, the layout compute.py reads. Usage: unpack_wspr_agg.py path/to/wspr_agg.parquet"""
import pyarrow.parquet as pq, pyarrow.compute as pc, pyarrow as pa, os, sys
D = os.path.join(os.path.dirname(__file__), '..', 'data', 'wspr'); os.makedirs(D, exist_ok=True)
pf = pq.ParquetFile(sys.argv[1]); buf = {}
def flush(eid):
    tb = pa.concat_tables(buf.pop(eid))
    tb = tb.drop(['event_id']).cast(pa.schema([('t', pa.timestamp('us')), ('band', pa.int64()), ('cls', pa.string()), ('n', pa.int64())]))
    pq.write_table(tb, os.path.join(D, f'{eid}.parquet'))
last = None
for i in range(pf.num_row_groups):
    tb = pf.read_row_group(i)
    ids = pc.cast(tb['event_id'], pa.string())
    for eid in pc.unique(ids).to_pylist():
        if last is not None and eid != last and last in buf: flush(last)
        buf.setdefault(eid, []).append(tb.filter(pc.equal(ids, eid))); last = eid
for eid in list(buf): flush(eid)
print('unpacked into', D)
