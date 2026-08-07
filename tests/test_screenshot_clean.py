import os
import tempfile
import pytest

def test_clean_screenshots():
    from lwck.io.screenshot import clean_screenshots
    
    with tempfile.TemporaryDirectory() as temp_dir:
        file1 = os.path.join(temp_dir, "test1.png")
        file2 = os.path.join(temp_dir, "test2.png")
        keep_file = os.path.join(temp_dir, ".gitkeep")
        
        open(file1, "w").close()
        open(file2, "w").close()
        open(keep_file, "w").close()
        
        assert os.path.exists(file1)
        assert os.path.exists(file2)
        assert os.path.exists(keep_file)
        
        clean_screenshots(output_dir=temp_dir)
        
        assert not os.path.exists(file1)
        assert not os.path.exists(file2)
        assert os.path.exists(keep_file)
