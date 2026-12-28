import json

from checkcel import Checkerator, Checkxtractor
from checkcel.validators import LinkedSetValidator, SetValidator


def roundtrip(tmp_path, validators):
    workbook = tmp_path / "template.xlsx"
    output = tmp_path / "template.json"
    Checkerator(output=workbook, validators=validators).generate()
    # The first worksheet contains the README.
    Checkxtractor(workbook, output, sheet=1, template_type="json").extract()
    return json.loads(output.read_text())["validators"]


def test_inline_set(tmp_path):
    columns = roundtrip(tmp_path, {"Color": SetValidator(valid_values=["Red", "Blue"])})
    assert columns == [
        {"name": "Color", "type": "SetValidator", "options": {"valid_values": ["Red", "Blue"]}}
    ]


def test_linked_sets(tmp_path):
    groups = ["Fruit", "Vegetables"]
    columns = roundtrip(tmp_path, {
        "Group": SetValidator(valid_values=groups),
        "Item": LinkedSetValidator(
            linked_column="Group",
            valid_values={"Fruit": ["Apple", "Pear"], "Vegetables": ["Carrot"]},
        ),
    })
    # LinkedSetValidator stores values as sets, so their order can vary.
    columns[1]["options"]["valid_values"]["Fruit"].sort()
    assert columns == [
        {"name": "Group", "type": "SetValidator", "options": {"valid_values": groups}},
        {
            "name": "Item",
            "type": "LinkedSetValidator",
            "options": {
                "linked_column": "Group",
                "valid_values": {"Fruit": ["Apple", "Pear"], "Vegetables": ["Carrot"]},
            },
        },
    ]
