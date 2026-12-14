import pytest
from c39_instrument_veto import instrument,ANCHOR,INSERT
from c39_term_audit import analyse

def test_guard_unchanged():
    old="before\n"+ANCHOR+"\nafter"
    assert instrument(old).replace(INSERT,"",1)==old
def test_duplicate_guard_rejected():
    with pytest.raises(ValueError):instrument(ANCHOR+ANCHOR)
def test_missing_guard_rejected():
    with pytest.raises(ValueError):instrument("other")
def sample():
    s=.65;c=.01**2*(1-s)*(1-3*s)
    rho=1e-5;v=8e-10;m=v+3*rho*c
    return "C39_VETO "+" ".join(f"{k}={x:.17g}" for k,x in dict(a=1e-10,phi=4.,s=s,H=1.,ddV=v,rho_idm=rho,curvature=c,meff2=m,margin=m,tolerance=1e-10).items())
def test_mass_decomposition():
    d=analyse(sample())
    assert d["count"]==1
    assert d["first"]["V_over_H2"]>0
    assert d["first"]["matter_over_H2"]<0
    assert not d["physical_no_go_proven"]
def test_no_event_fails():
    with pytest.raises(ValueError):analyse("unrelated")
def test_threshold_change_rejected():
    with pytest.raises(ValueError):analyse(sample().replace("tolerance=1e-10","tolerance=2e-10"))
def test_multiple_events_retained():
    assert analyse(sample()+"\n"+sample())["count"]==2
