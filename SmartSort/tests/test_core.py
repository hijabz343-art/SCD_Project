import os
import pytest
from core.organizer import Organizer
from core.rules import RuleEngine
from core.duplicate import find_duplicates

@pytest.fixture
def default_config():
    return {
        "rules": [
            {"name": "TestRule", "condition": "name_contains", "value": "invoice", "destination": "Finance"}
        ],
        "categories": {
            "Images": [".jpg", ".png"],
            "Documents": [".pdf", ".txt"]
        },
        "size_thresholds": {
            "small_mb": 5,
            "medium_mb": 50
        }
    }

def test_categorize_by_extension(default_config):
    organizer = Organizer(default_config)
    assert organizer.categorize_by_extension("test.jpg") == "Images"
    assert organizer.categorize_by_extension("doc.pdf") == "Documents"
    assert organizer.categorize_by_extension("unknown.xyz") == "Others"

def test_rules_engine(default_config):
    rules = default_config["rules"]
    engine = RuleEngine(rules)
    
    assert engine.apply_rules("my_invoice_2023.pdf") == "Finance"
    assert engine.apply_rules("regular_file.txt") is None

def test_find_duplicates(tmp_path):
    file1 = tmp_path / "file1.txt"
    dir1 = tmp_path / "dir1"
    dir1.mkdir()
    file2 = dir1 / "file1.txt"
    
    file1.write_text("duplicate content")
    file2.write_text("duplicate content")
    
    file3 = tmp_path / "file3.txt"
    file3.write_text("unique content")
    
    files = [str(file1), str(file2), str(file3)]
    
    dupes = find_duplicates(files)
    assert len(dupes) == 1
    assert len(dupes[0]) == 2
