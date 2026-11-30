from incoterm_check.check import check_one
from incoterm_check.terms import normalize_code


def codes(findings):
    return [f.code for f in findings]


def test_normal_fob_ok():
    assert check_one("FOB", "Shanghai", "sea") == []


def test_alias_and_extra_words():
    assert normalize_code("free on board") == "FOB"
    assert normalize_code("FOB Shanghai") == "FOB"
    assert check_one("Ex Works", "Seller warehouse, Almaty", "road") == []


def test_missing_term_and_place():
    assert codes(check_one("", "Shanghai")) == ["missing-term"]
    assert codes(check_one("FOB", "")) == ["missing-place"]
    assert codes(check_one("DAP", "   ")) == ["missing-place"]


def test_unknown_term():
    f = check_one("XYZ", "Paris")
    assert codes(f) == ["unknown-term"]


def test_withdrawn_dat_and_ddu():
    f = check_one("DAT", "Rotterdam terminal")
    assert codes(f) == ["withdrawn-term"]
    assert f[0].level == "error"
    assert "DPU" in f[0].message
    w = check_one("DDU", "Almaty", allow_withdrawn=True)
    assert codes(w) == ["withdrawn-term"]
    assert w[0].level == "warning"


def test_water_term_on_air():
    f = check_one("CIF", "Hamburg", "air")
    assert codes(f) == ["water-term-wrong-mode"]
    assert check_one("CIF", "Hamburg", "sea") == []
    assert check_one("FOB", "Hamburg", "truck")[0].code == "water-term-wrong-mode"
    # any-mode terms do not complain
    assert check_one("CIP", "Almaty", "air", "yes") == []


def test_insurance_cip_cif():
    assert "insurance-required" in codes(check_one("CIP", "Paris", "rail", "no"))
    assert "insurance-required" in codes(check_one("CIF", "Hamburg", "sea", "0"))
    assert check_one("CIP", "Paris", "rail", "yes") == []
    assert check_one("FOB", "Hamburg", "sea", "no") == []  # insurance not required by the term
    f = check_one("CIP", "Paris", "rail", "maybe")
    assert codes(f) == ["insurance-unrecognised"]
    assert f[0].level == "warning"


def test_case_and_whitespace():
    assert check_one("  fob ", "  Shanghai  ", "OCEAN") == []
    assert check_one("delivered at place unloaded", "Warehouse 4") == []
