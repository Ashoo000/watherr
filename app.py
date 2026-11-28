import requests
from flask import (Flask, render_template, request, Response,
                   redirect, url_for, flash, abort, jsonify)

from db import init_db, save_search, get_search, get_history, clear_history
from weather import get_weather
from pdf_report import build_pdf, build_world_pdf
from world import fetch_chunk, cached_rows, CHUNK_SIZE
from countries import COUNTRIES

app = Flask(__name__)
app.secret_key = "change-this-to-any-random-string"

init_db()


# ---------- Home page: city / company search ----------
@app.route("/", methods=["GET", "POST"])
def index():
    weather = None
    search_id = None

    if request.method == "POST":
        query = request.form.get("query", "").strip()

        if not query:
            flash("Please enter a city or company name first.")
        else:
            try:
                weather = get_weather(query)
                search_id = save_search(weather)
            except ValueError as e:
                flash(str(e))
            except requests.RequestException:
                flash("Internet or weather server problem. Please try again.")

    return render_template("index.html", weather=weather, search_id=search_id,
                           history=get_history(limit=10))


# ---------- PDF of one search ----------
@app.route("/download-pdf/<int:search_id>")
def download_pdf(search_id):
    weather = get_search(search_id)
    if weather is None:
        abort(404)
    pdf_bytes = build_pdf(weather)
    return Response(
        pdf_bytes,
        mimetype="application/pdf",
        headers={
            "Content-Disposition": 'attachment; filename="weather.pdf"',
            "Content-Length": str(len(pdf_bytes)),
            "Cache-Control": "no-store",
        },
    )


# ---------- Clear history ----------
@app.route("/clear-history", methods=["POST"])
def clear():
    clear_history()
    flash("History deleted.")
    return redirect(url_for("index"))


# ---------- World weather (all countries) ----------
@app.route("/world")
def world():
    return render_template("world.html", total=len(COUNTRIES))


@app.route("/api/world")
def api_world():
    start = request.args.get("start", 0, type=int)
    return jsonify({
        "items": fetch_chunk(start),
        "next": start + CHUNK_SIZE,
        "total": len(COUNTRIES),
    })


@app.route("/download-world-pdf")
def download_world_pdf():
    rows = cached_rows()
    if not rows:
        abort(404)
    pdf_bytes = build_world_pdf(rows)
    return Response(
        pdf_bytes,
        mimetype="application/pdf",
        headers={
            "Content-Disposition": 'attachment; filename="world_weather.pdf"',
            "Content-Length": str(len(pdf_bytes)),
            "Cache-Control": "no-store",
        },
    )


if __name__ == "__main__":
    app.run(debug=True)