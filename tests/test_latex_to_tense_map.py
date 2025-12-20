from langcheck.latex_to_tense_map import strip_tabular_blocks


def test_strip_tabular_blocks_removes_tables() -> None:
    sample = (
        "Intro text.\n"
        "\\begin{tabular}{ll}\n"
        "A & B \\\\\n"
        "C & D \\\\\n"
        "\\end{tabular}\n"
        "Conclusion text.\n"
    )

    result = strip_tabular_blocks(sample)

    assert "Intro text." in result
    assert "Conclusion text." in result
    assert "\\begin{tabular}" not in result
    assert "\\end{tabular}" not in result
    assert "A & B" not in result
