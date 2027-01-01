"""Use the submission boundary only for the final coalition decision.
From longrun: OPENBLAS_NUM_THREADS=1 python council/independence_risk.py run
"""
from pathlib import Path
def eligible(risk):
    return risk<1.30
assert eligible(1.0) and eligible(1.299999) and not eligible(1.30)
code=Path('council/coalition.py').read_text()
assert code.count('ok=risk<=1')==1
exec(code.replace('ok=risk<=1','ok=eligible(risk)').replace("out=Path('council/coalition')","out=Path('council/independence_risk')"))
