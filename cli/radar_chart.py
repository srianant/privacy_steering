"""Console-script entry for `radar-chart`.

Thin shim — argparse + business logic live in viz.radar_chart.main(). The
module is also runnable via `python -m viz.radar_chart`.
"""

from viz.radar_chart import main

if __name__ == "__main__":
    raise SystemExit(main())
