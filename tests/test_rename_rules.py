# tests/test_rename_rules.py
from app.rename_rules import apply_rename_rule, check_model_match

def test_apply_rename_rule_success():
    assert apply_rename_rule("2020-01-01_UNKNOWN") == "2020-01-01_PENTAX-K10D"
    assert apply_rename_rule("UNKNOWN_photo") == "PENTAX-K10D_photo"
    assert apply_rename_rule("trip UNKNOWN data") == "trip PENTAX-K10D data"

def test_apply_rename_rule_no_match():
    assert apply_rename_rule("IMG_0001") is None
    assert apply_rename_rule("2020_unknown") is None # Case sensitive UNKNOWN

def test_check_model_match():
    assert check_model_match("PENTAX K10D") is True
    assert check_model_match("  PENTAX K10D  ") is True
    assert check_model_match("PENTAX   K10D") is True
    assert check_model_match("Canon EOS R7") is False
    assert check_model_match(None) is False
