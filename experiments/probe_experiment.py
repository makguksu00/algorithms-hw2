"""Render the chaining-only experiment as SVG using the standard library."""

from xml.etree import ElementTree as ET


def write_chaining_svg(rows, path):
    svg = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", viewBox="0 0 760 470",
                     role="img", **{"aria-label": "Chaining search cost by load factor"})
    canvas = ET.SubElement(svg, "g", style="font:15px sans-serif;fill:#15352e")

    def label(x, y, content, **attrs):
        ET.SubElement(canvas, "text", x=str(x), y=str(y), **attrs).text = content

    def line(x1, y1, x2, y2, color):
        ET.SubElement(canvas, "line", x1=str(x1), y1=str(y1),
                      x2=str(x2), y2=str(y2), stroke=color)

    ET.SubElement(canvas, "rect", width="760", height="470", fill="#ffffff")
    label(74, 35, "Chaining search cost by load factor", style="font-size:24px;font-weight:bold")
    label(74, 62, "Mean nodes examined")
    for tick in range(5):
        x = 74 + 144 * tick
        y = 382 - 72 * tick
        line(74, y, 650, y, "#dbe7e3")
        line(x, 80, x, 382, "#dbe7e3")
        label(x, 405, str(tick), **{"text-anchor": "middle"})
        label(62, y + 5, str(tick), **{"text-anchor": "end"})
    label(362, 438, "Target load factor α", **{"text-anchor": "middle"})
    for name, color, observed, expected in (("Successful", "#00776b", 3, 5),
                                            ("Unsuccessful", "#a83c27", 4, 6)):
        for metric, dash in ((observed, None), (expected, "5 5")):
            points = " ".join(f"{74 + 144 * row[0]:.2f},{382 - 72 * row[metric]:.2f}" for row in rows)
            attrs = {"stroke-dasharray": dash} if dash else {}
            ET.SubElement(canvas, "polyline", points=points, fill="none", stroke=color,
                          **{"stroke-width": "2", **attrs})
        for row in rows:
            ET.SubElement(canvas, "circle", cx=str(74 + 144 * row[0]),
                          cy=str(382 - 72 * row[observed]), r="3.5", fill=color)
        label(672, 382 - 72 * rows[-1][observed] + 5, name, fill=color, style="font-size:12px")
    label(74, 460, "Dots and solid lines: measured. Dashed lines: theory.", style="font-size:12px")
    ET.ElementTree(svg).write(path, encoding="utf-8", xml_declaration=True)


if __name__ == "__main__":
    import sys

    from .compare_experiment import main

    sys.argv.append("--chain-only")
    main()
