"""Қате тесттің CI-ді тоқтататынын көрсетуге арналған басқарылатын сынақ."""
import os


def test_training_quality_gate():
    assert os.getenv('TRAINING_FAILURE','false').lower() != 'true', 'Оқу сынағы: әдейі енгізілген қате'
