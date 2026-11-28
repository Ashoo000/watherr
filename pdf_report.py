from datetime import datetime
from fpdf import FPDF


def clean(text):
    """Helvetica sirf latin-1 support karta hai."""
    return str(text).encode("latin-1", "replace").decode("latin-1")


# ---------- Aik city ka PDF ----------
def build_pdf(w):
    pdf = FPDF(orientation="P", unit="mm", format="A4")
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()

    # Title bar
    pdf.set_fill_color(37, 99, 235)
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Helvetica", "B", 22)
    pdf.cell(0, 18, clean(f"{w['city']}, {w['country']}"), fill=True, align="C",
             new_x="LMARGIN", new_y="NEXT")

    pdf.set_text_color(90, 90, 90)
    pdf.set_font("Helvetica", "", 10)
    pdf.cell(0, 8, clean(f"Searched for: {w['searched_for']}   |   Local time: {w['local_time']}"),
             align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(4)

    # Big temperature
    pdf.set_text_color(30, 30, 30)
    pdf.set_font("Helvetica", "B", 40)
    pdf.cell(0, 18, clean(f"{w['temp_c']}\u00b0C"), align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "B", 14)
    pdf.cell(0, 9, clean(w["condition"]), align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(4)

    # Description
    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(0, 8, "Summary", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 11)
    pdf.multi_cell(0, 6, clean(w["description"]), new_x="LMARGIN", new_y="NEXT")
    pdf.ln(4)

    # Details table
    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(0, 8, "Current Details", new_x="LMARGIN", new_y="NEXT")
    details = [
        ("Feels like", f"{w['feels_like_c']}\u00b0C"),
        ("Humidity", f"{w['humidity']}%"),
        ("Wind", f"{w['wind_kph']} km/h ({w['wind_dir']})"),
        ("Pressure", f"{w['pressure_mb']} mb"),
        ("Visibility", f"{w['vis_km']} km"),
        ("UV index", w["uv"]),
        ("Cloud cover", f"{w['cloud']}%"),
        ("Sunrise / Sunset", f"{w['sunrise']} / {w['sunset']}"),
    ]
    for i, (label, value) in enumerate(details):
        pdf.set_fill_color(*((241, 245, 251) if i % 2 == 0 else (255, 255, 255)))
        pdf.set_font("Helvetica", "B", 10)
        pdf.cell(60, 9, clean(label), border=1, fill=True)
        pdf.set_font("Helvetica", "", 10)
        pdf.cell(0, 9, clean(value), border=1, fill=True, new_x="LMARGIN", new_y="NEXT")
    pdf.ln(6)

    # Forecast table
    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(0, 8, "3-Day Forecast", new_x="LMARGIN", new_y="NEXT")
    cols = [("Date", 38), ("Condition", 62), ("High", 28), ("Low", 28), ("Rain", 30)]
    pdf.set_font("Helvetica", "B", 10)
    pdf.set_fill_color(30, 64, 175)
    pdf.set_text_color(255, 255, 255)
    for name, width in cols:
        pdf.cell(width, 9, name, border=1, align="C", fill=True)
    pdf.ln()

    pdf.set_font("Helvetica", "", 10)
    pdf.set_text_color(30, 30, 30)
    for i, d in enumerate(w["forecast"]):
        pdf.set_fill_color(*((241, 245, 251) if i % 2 == 0 else (255, 255, 255)))
        row = [d["date"], d["condition"], f"{d['max_c']}\u00b0C", f"{d['min_c']}\u00b0C", f"{d['rain_chance']}%"]
        for (name, width), value in zip(cols, row):
            pdf.cell(width, 9, clean(value)[:30], border=1, align="C", fill=True)
        pdf.ln()

    # Footer
    pdf.set_y(-20)
    pdf.set_font("Helvetica", "I", 8)
    pdf.set_text_color(120, 120, 120)
    pdf.cell(0, 8, f"Generated on {datetime.now().strftime('%Y-%m-%d %H:%M')} | Data: WeatherAPI.com",
             align="C")

    return bytes(pdf.output())


# ---------- Sab countries ka PDF ----------
def build_world_pdf(rows):
    pdf = FPDF(orientation="L", unit="mm", format="A4")
    pdf.set_auto_page_break(auto=False)
    pdf.add_page()

    pdf.set_fill_color(37, 99, 235)
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Helvetica", "B", 18)
    pdf.cell(0, 14, "World Weather Report (Capital Cities)", fill=True, align="C",
             new_x="LMARGIN", new_y="NEXT")
    pdf.set_text_color(90, 90, 90)
    pdf.set_font("Helvetica", "", 9)
    pdf.cell(0, 8, f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}  |  Countries: {len(rows)}",
             align="C", new_x="LMARGIN", new_y="NEXT")

    cols = [("Country", 55), ("Capital", 45), ("Temp (C)", 25), ("Feels (C)", 25),
            ("Condition", 55), ("Humidity", 25), ("Wind kph", 25)]

    def header():
        pdf.set_font("Helvetica", "B", 10)
        pdf.set_fill_color(30, 64, 175)
        pdf.set_text_color(255, 255, 255)
        for name, width in cols:
            pdf.cell(width, 8, name, border=1, align="C", fill=True)
        pdf.ln()
        pdf.set_font("Helvetica", "", 9)
        pdf.set_text_color(30, 30, 30)

    header()
    for i, r in enumerate(rows):
        if pdf.get_y() > 190:
            pdf.add_page()
            header()
        pdf.set_fill_color(*((241, 245, 251) if i % 2 == 0 else (255, 255, 255)))
        values = [r["country"], r["capital"], r["temp_c"], r["feels_like_c"],
                  r["condition"], f"{r['humidity']}%", r["wind_kph"]]
        for (name, width), v in zip(cols, values):
            pdf.cell(width, 7, clean(v)[:30], border=1, align="C", fill=True)
        pdf.ln()

    return bytes(pdf.output())