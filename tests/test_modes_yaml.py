import os
import tempfile
import pytest

def test_load_save_custom_modes_yaml():
    from lwck.config.settings import load_custom_modes, save_custom_modes

    with tempfile.TemporaryDirectory() as temp_dir:
        yaml_file = os.path.join(temp_dir, "modes.yaml")
        
        sample_modes = [
            {
                "id": "custom_routine_1",
                "display_name": "Routine 1",
                "actions": ["help", "search", "area_center_base"]
            },
            {
                "id": "custom_routine_2",
                "display_name": "Routine 2",
                "actions": ["stamina", "gift"]
            }
        ]
        
        save_custom_modes(sample_modes, filepath=yaml_file)
        assert os.path.exists(yaml_file)
        
        loaded_modes = load_custom_modes(filepath=yaml_file)
        assert len(loaded_modes) == 2
        assert loaded_modes[0]["id"] == "custom_routine_1"
        assert loaded_modes[0]["actions"] == ["help", "search", "area_center_base"]
        assert loaded_modes[1]["actions"] == ["stamina", "gift"]
