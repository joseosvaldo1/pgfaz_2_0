"""Ponto de entrada para ``python -m app``."""

from app.ui.main_window import MainWindow


def main() -> None:
    """Inicializa a interface gráfica."""
    window = MainWindow()
    window.mainloop()


if __name__ == "__main__":
    main()
