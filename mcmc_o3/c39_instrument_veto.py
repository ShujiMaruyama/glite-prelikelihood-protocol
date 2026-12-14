"""Instrument only the existing rejection branch; retain original C guard."""
import argparse,hashlib,json
from pathlib import Path

ANCHOR="""    class_test((pba->rims_enforce_stability == _TRUE_) &&
               (pvecback[pba->index_bg_rims_stability_margin] < -pba->rims_stability_tolerance),"""
INSERT="""    if ((pba->rims_enforce_stability == _TRUE_) &&
        (pvecback[pba->index_bg_rims_stability_margin] < -pba->rims_stability_tolerance)) {
      fprintf(stderr, "C39_VETO a=%.17g phi=%.17g s=%.17g H=%.17g ddV=%.17g rho_idm=%.17g curvature=%.17g meff2=%.17g margin=%.17g tolerance=%.17g\\n",
              a, phi, rims_s_value, pvecback[pba->index_bg_H],
              pvecback[pba->index_bg_ddV_scf], pvecback[pba->index_bg_rho_idm],
              rims_mass_curvature_value, pvecback[pba->index_bg_rims_meff2],
              pvecback[pba->index_bg_rims_stability_margin], pba->rims_stability_tolerance);
      fflush(stderr);
    }
"""
def instrument(source):
    if source.count(ANCHOR)!=1 or "C39_VETO" in source:
        raise ValueError("Original unique stability guard required")
    revised=source.replace(ANCHOR,INSERT+ANCHOR)
    if revised.replace(INSERT,"",1)!=source:
        raise ValueError("Non-diagnostic source modification")
    return revised
def sha(b):return hashlib.sha256(b).hexdigest()
def main():
    p=argparse.ArgumentParser()
    p.add_argument("source",type=Path)
    p.add_argument("receipt",type=Path)
    a=p.parse_args()
    if a.receipt.exists():raise FileExistsError(a.receipt)
    old=a.source.read_bytes()
    new=instrument(old.decode()).encode()
    a.receipt.parent.mkdir(parents=True,exist_ok=True)
    a.receipt.write_text(json.dumps({"original_source_sha256":sha(old),
        "instrumented_source_sha256":sha(new),"insertion_sha256":sha(INSERT.encode()),
        "original_guard_preserved":True},indent=2)+"\n")
    a.source.write_bytes(new)
if __name__=="__main__":main()
