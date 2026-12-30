import pandas as pd

from checkcel import Checkcel
from checkcel.validators import IntValidator, TextValidator, UniqueValidator


def test_empty_and_duplicate_rows_are_reported_separately():
    validator = UniqueValidator()
    check = Checkcel(
        data=pd.DataFrame({"code": ["a", "", "a", ""]}),
        validators={"code": validator},
    )
    assert not check.validate()
    assert validator.bad["invalid_empty"] == {2, 4}
    assert validator.bad["invalid_unique"]["a"] == {3}
    assert not validator.bad["invalid_set"]
    assert any("Empty fields in rows: [2, 4]" in line for line in check.logs)
    assert any("Value: 'a' in rows: [3]" in line for line in check.logs)


def test_invalid_number_rows_do_not_include_blanks():
    validator = IntValidator()
    check = Checkcel(
        data=pd.DataFrame({"count": ["", "not-a-number", "0"]}),
        validators={"count": validator},
    )
    assert not check.validate()
    assert validator.bad["invalid_empty"] == {1}
    assert validator.bad["invalid_set"] == {"not-a-number"}
    assert any("Empty fields in rows: [1]" in line for line in check.logs)
    assert any("Invalid fields: ['not-a-number'] in rows: [2]" in line for line in check.logs)


def test_allowed_blanks_are_not_reported():
    validator = TextValidator(empty_ok=True)
    check = Checkcel(data=pd.DataFrame({"note": ["", ""]}), validators={"note": validator})
    assert check.validate()
    assert not validator.bad["invalid_empty"]
