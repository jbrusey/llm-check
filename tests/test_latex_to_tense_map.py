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


def test_strip_tabular_blocks_handles_optional_arguments() -> None:
    sample = (
        "Start.\n"
        "\\begin{tabular}[t]{|c|c|}\n"
        "X & Y \\\\\n"
        "\\end{tabular}\n"
        "End.\n"
    )

    result = strip_tabular_blocks(sample)

    assert "Start." in result
    assert "End." in result
    assert "X & Y" not in result


def test_strip_nested_tabular_blocks() -> None:
    sample = r"""
\begin{table}
    \centering
    \caption{Comparison of average network lifetime (years) under varying channel constraint \(M\) for the temperature dataset (\(\lambda = 0.5\)).}
    \label{tab:lifetime_comparison}
    \begin{tabular}{c|ccccc}
        \toprule
        \multirow{2}{*}{\(M\)} 
        & \multicolumn{5}{c}{Average Network Lifetime (Years)} \\
        \cmidrule(lr){2-6}
        & \ac{rr} 
        & \ac{waoi}
        & \ac{waoii} 
        & \begin{tabular}{c}\ac{fwaoii}\\ (\(\eta=200\))\end{tabular}
        & \begin{tabular}{c}\ac{fwaoii} \\ (\(\eta=100\))\end{tabular} \\
        \midrule
        1  & 1.848 & 1.848 & 2.622 & 2.326 & 2.094 \\
        2  & 1.127 & 1.127 & 2.494 & 2.274 & 2.012 \\
        5  & 0.519 & 0.519 & 2.440 & 2.203 & 1.976 \\
        10 & 0.273 & 0.273 & 2.312 & 2.136 & 1.913 \\
        \bottomrule
    \end{tabular}
\end{table}
    """
    result = strip_tabular_blocks(sample)
    assert "\\begin{tabular}" not in result
    assert "\\end{tabular}" not in result
    assert "Comparison of average" in result
    assert "Average Network Lifetime" not in result
