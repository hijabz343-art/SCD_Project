import os
import pytest
from core.file_op import FileOperation

def test_move_and_undo(tmp_path):
    src_dir = tmp_path / "src"
    dest_dir = tmp_path / "dest"
    src_dir.mkdir()
    
    test_file = src_dir / "test.txt"
    test_file.write_text("hello world")
    
    dest_file = dest_dir / "test.txt"
    
    file_op = FileOperation()
    file_op.log_file = str(tmp_path / "test_log.json")
    
    assert file_op.move_file(str(test_file), str(dest_file)) == True
    assert not test_file.exists()
    assert dest_file.exists()
    
    count = file_op.undo_last_operation(batch_size=1)
    assert count == 1
    assert test_file.exists()
    assert not dest_file.exists()
