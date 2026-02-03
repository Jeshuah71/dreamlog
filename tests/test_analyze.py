from dreamlog.analyze import detect_motifs, surreal_score

def test_detect_motifs_basic():
    t = "I was flying over the ocean and then my teeth fell out."
    motifs = detect_motifs(t)
    assert "flying" in motifs
    assert "water" in motifs
    assert "teeth" in motifs

def test_surreal_score_range():
    s = surreal_score("calm happy beautiful")
    assert 0 <= s <= 100
