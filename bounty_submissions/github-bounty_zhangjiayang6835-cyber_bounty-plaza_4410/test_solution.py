import pytest
from solution import arbitrate_axi_beat_frames, get_qos_grant_carry_mask, get_awid_hazard_vector, check_starvation_free

def test_arbitrate_axi_beat_frames_normal():
    """Testa casos normais de arbitragem de frames AXI."""
    assert arbitrate_axi_beat_frames(10, 20) == True
    assert arbitrate_axi_beat_frames(0, 20) == True

def test_arbitrate_axi_beat_frames_exact_ceiling():
    """Testa o caso exato do limite (VEC-14-EXACT-CEILING-BOUNDARY)."""
    assert arbitrate_axi_beat_frames(20, 20) == True

def test_arbitrate_axi_beat_frames_exceeds_ceiling():
    """Testa quando o comprimento excede o limite."""
    assert arbitrate_axi_beat_frames(21, 20) == False

def test_arbitrate_axi_beat_frames_negative():
    """Testa comprimento negativo."""
    assert arbitrate_axi_beat_frames(-1, 20) == False

def test_qos_grant_carry_mask():
    """Testa a máscara de carry do QoS Grant."""
    mask = get_qos_grant_carry_mask()
    assert mask == 0xFFFFFFFFFFFFFFFF

def test_awid_hazard_vector():
    """Testa o vetor de perigo do AWID."""
    vector = get_awid_hazard_vector()
    assert vector == 0xFFFFFFFFFFFFFFFF

def test_check_starvation_free():
    """Testa a verificação de starvation."""
    assert check_starvation_free() == True
