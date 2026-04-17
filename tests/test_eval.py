from covidence.eval import spans_to_token_labels, token_f1


def test_spans_to_token_labels_exact():
    tokens = "adults with chronic low back pain received yoga".split()
    labels = spans_to_token_labels(["chronic low back pain"], tokens)
    assert labels == [0, 0, 1, 1, 1, 1, 0, 0]


def test_spans_case_insensitive():
    tokens = "Adults with CHRONIC low back pain".split()
    labels = spans_to_token_labels(["chronic low back pain"], tokens)
    assert labels == [0, 0, 1, 1, 1, 1]


def test_token_f1_perfect():
    s = token_f1([1, 1, 0, 0], [1, 1, 0, 0])
    assert s.f1 == 1.0 and s.precision == 1.0 and s.recall == 1.0


def test_token_f1_partial():
    s = token_f1([1, 1, 1, 0], [1, 1, 0, 0])  # 2 tp, 1 fp, 0 fn
    assert s.tp == 2 and s.fp == 1 and s.fn == 0
    assert abs(s.precision - 2 / 3) < 1e-9
    assert s.recall == 1.0
