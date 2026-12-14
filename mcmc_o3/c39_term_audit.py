"""Read all native veto events; no physical promotion or gate relaxation."""
import argparse,json,math
from pathlib import Path
FIELDS=("a","phi","s","H","ddV","rho_idm","curvature","meff2","margin","tolerance")
def analyse(log):
    rows=[]
    for line in log.splitlines():
        if not line.startswith("C39_VETO "):continue
        d=dict(x.split("=",1) for x in line.split()[1:])
        if set(d)!=set(FIELDS):raise ValueError("Unexpected native fields")
        r={k:float(d[k]) for k in FIELDS}
        if not all(map(math.isfinite,r.values())):raise ValueError("Nonfinite veto terms")
        if not(0<r["a"] and 0<r["H"] and 0<r["s"]<1 and r["rho_idm"]>=0 and r["tolerance"]==1e-10 and r["margin"]<-r["tolerance"]):
            raise ValueError("Original veto inconsistent")
        h2=r["H"]**2
        v=r["ddV"]/h2
        m=3*r["rho_idm"]*r["curvature"]/h2
        scale=abs(v)+abs(m)
        residual=abs(v+m-r["margin"])
        if residual>max(1e-15*scale,1e-25) or not math.isclose(r["meff2"]/h2,r["margin"],rel_tol=1e-14):
            raise ValueError("Source mass reconstruction failed")
        expected=.01**2*(1-r["s"])*(1-3*r["s"])
        if not math.isclose(expected,r["curvature"],rel_tol=1e-10,abs_tol=1e-16):
            raise ValueError("Frozen mass law mismatch")
        rows.append(dict(r,V_over_H2=v,matter_over_H2=m,
            reconstruction_residual=residual,cancellation_condition=scale/abs(r["margin"]),
            excess_below_threshold=-r["margin"]-r["tolerance"]))
    if not rows:raise ValueError("No native veto event; do not infer cause")
    return {"events":rows,"count":len(rows),"first":rows[0],
            "precision_convergence_tested":False,"physical_no_go_proven":False,
            "normalized_background_solved":False}
def main():
    p=argparse.ArgumentParser();p.add_argument("log",type=Path);p.add_argument("out",type=Path)
    a=p.parse_args()
    if a.out.exists():raise FileExistsError(a.out)
    a.out.write_text(json.dumps(analyse(a.log.read_text()),indent=2,allow_nan=False)+"\n")
if __name__=="__main__":main()
