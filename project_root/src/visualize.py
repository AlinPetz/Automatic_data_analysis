import matplotlib.pyplot as plt


def plot_heatmap(matrix, title="Heatmap"):
    fig, ax = plt.subplots(figsize=(16, 10))

    im = ax.imshow(
        matrix.values,
        aspect="auto",
        cmap="YlGnBu"
    )

    ax.set_xticks(range(len(matrix.columns)))
    ax.set_xticklabels(matrix.columns, rotation=45, ha="right")

    ax.set_yticks(range(len(matrix.index)))
    ax.set_yticklabels(matrix.index)

    for i in range(len(matrix.index)):
        for j in range(len(matrix.columns)):
            value = int(matrix.iloc[i, j])

            text_color = "black" if value < matrix.values.max() * 0.5 else "white"

            ax.text(
                j,
                i,
                value,
                ha="center",
                va="center",
                fontsize=8,
                color=text_color,
                fontweight="bold"
            )

    ax.set_title(title)

    fig.colorbar(im)

    plt.tight_layout()
    plt.show()