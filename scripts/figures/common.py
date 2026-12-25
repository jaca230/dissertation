"""File output shared by manuscript figures. No GUI or running kernel required."""

from pathlib import Path

if __package__:
    from . import style
else:
    import style

ROOT = Path(__file__).resolve().parents[2]
GENERATED = ROOT / "resources/figures/generated"
__all__ = ["GENERATED", "ROOT", "save", "style"]


def save(fig, name, *, formats=("pdf",), tight=False):
    """Export in the requested order, which can affect constrained layout."""
    path = GENERATED / name
    path.parent.mkdir(parents=True, exist_ok=True)
    for ext in formats:
        fig.savefig(
            path.with_suffix("." + ext),
            bbox_inches="tight" if tight else None,
            metadata={"CreationDate": None} if ext == "pdf" else None,
        )
        print(f"Generated {name}.{ext}")
