from pathlib import Path

from fpdf import FPDF

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "manual" / "router_manual.pdf"

SECTIONS = [
    (
        "Aurora AX1 router manual",
        "This manual covers the Aurora AX1 home router. It does not cover other models.",
    ),
    (
        "LED indicators",
        "A solid green power LED means the router is on. A blinking red LED means the router cannot reach the internet. A solid blue LED means Wi-Fi is active.",
    ),
    (
        "Factory reset",
        "To factory reset the Aurora AX1, hold the reset button on the back for 10 seconds until the power LED blinks. The router restarts with the default settings.",
    ),
    (
        "Admin password",
        "Open http://192.168.0.1 and sign in with the admin password printed on the label under the router. Change that password on the Administration page. The default Wi-Fi password is also on the label.",
    ),
    (
        "Slow Wi-Fi",
        "If Wi-Fi is slow, move the router away from metal objects, use the 5 GHz network, and restart the router by unplugging it for 30 seconds.",
    ),
    (
        "Firmware",
        "Open the Firmware page and select Check for updates. Install the update and wait until the power LED is solid green. Do not unplug the router during the update.",
    ),
    (
        "No internet",
        "If there is no internet, check that the WAN cable is connected to the modem, restart the modem, and then restart the Aurora AX1. A blinking red LED confirms the outage.",
    ),
]


def main() -> None:
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()
    pdf.set_font("Helvetica", size=12)
    for title, body in SECTIONS:
        pdf.set_font("Helvetica", style="B", size=14)
        pdf.multi_cell(pdf.epw, 8, title)
        pdf.set_font("Helvetica", size=12)
        pdf.multi_cell(pdf.epw, 7, body)
        pdf.ln(4)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    pdf.output(str(OUT))
    print(OUT)


if __name__ == "__main__":
    main()
