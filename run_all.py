"""Reproduce chapter computations in a new directory, preserving archived outputs."""
import argparse, pathlib, hashlib, shutil, subprocess, sys, json, os
import pandas as pd
from verify_reproduction import verify_tables

def main():
    p=argparse.ArgumentParser();p.add_argument('dataset');p.add_argument('output');a=p.parse_args();data=pathlib.Path(a.dataset).resolve();out=pathlib.Path(a.output).resolve();src=pathlib.Path(__file__).resolve().parent
    if out.exists() and any(out.iterdir()):raise SystemExit('Output directory must be empty.')
    sha=hashlib.sha256(data.read_bytes()).hexdigest();expected='c4ca763681b570e42c2c9bef04e0f2c2e293bea4efaf67f92c5d2d9e4371de9e'
    if sha!=expected:raise SystemExit(f'Input ZIP checksum mismatch: {sha}')
    out.mkdir(parents=True,exist_ok=True);primary=out/'ewqi7';main=out/'main';extra=out/'selection';fig=out/'figures';primary.mkdir();main.mkdir();extra.mkdir();fig.mkdir()
    for name in ['analysis.py','validation_extension.py','supplementary_figures.py']:shutil.copy2(src/'prior_validated/ewqi7'/name,primary/name)
    def run(script,*args):subprocess.run([sys.executable,str(script),*map(str,args)],check=True,env={**os.environ,'OPENBLAS_NUM_THREADS':'1','OMP_NUM_THREADS':'1','MKL_NUM_THREADS':'1'})
    run(primary/'analysis.py',data);run(primary/'validation_extension.py',data);run(primary/'supplementary_figures.py');run(src/'R1/r1_experiment.py',data,main);run(src/'selection_audit.py',data,main/'post_errors.csv',extra);run(src/'chapter_figures.py',main/'performance.csv',fig)
    checks=verify_tables(src, primary, main, extra)
    (out/'reproduction_checks.json').write_text(json.dumps(checks,indent=2)+'\n', encoding='utf-8')
    matched=sum(x['status']=='match' for x in checks)
    diagnostic=sum(x['status']=='match_with_documented_diagnostic_tolerance' for x in checks)
    failed=len(checks)-matched-diagnostic
    print(f'CSV verification: {matched} strict, {diagnostic} documented diagnostic tolerance, {failed} failed / {len(checks)}')
    if failed:raise SystemExit('Archived tables differ or are missing; inspect reproduction_checks.json')

if __name__=='__main__':
    main()
