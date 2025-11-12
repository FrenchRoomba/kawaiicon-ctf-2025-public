import os
import sys
import requests
from flask import Flask, render_template, session, abort, request
from search import search, autocomplete

app = Flask(
    __name__,
    static_url_path="/static",
    static_folder="static",
)

SECRET_KEY = os.getenv("SECRET_KEY")
ADMIN_TOKEN = os.getenv("ADMIN_TOKEN")
MARVIN_ENDPOINT = os.getenv("MARVIN_ENDPOINT")
SESSION_COOKIE_HTTPONLY = False
app.config.from_object(__name__)

@app.route("/")
def _index():
    return render_template("index.html")

@app.route("/admin")
def _admin():
    if "is_admin" not in session:
        abort(403)
        return
    if not session["is_admin"]:
        abort(403)
        return
    return render_template("admin.html", flag=os.getenv("FLAG"))

@app.route("/adminAuth")
def _adminAuth():
    if request.args.get("token") == ADMIN_TOKEN:
        session["is_admin"] = True
        return "1", 200
    else:
        return "0", 401

@app.route("/report-a-bug", methods=["GET", "POST"])
def _contact_us():
    if request.method == "POST":
        link = request.form.get("link")
        requests.post(MARVIN_ENDPOINT, json={
          "url": link
        }, headers={
          "X-SSRF-Protection": "1"
        })
        return render_template("report-a-bug.html", msg="Thanks! Admin Marvin will take a look.")
    return render_template("report-a-bug.html")

@app.route("/search")
def _search():
    return render_template("search.html")

@app.route("/search-autocomplete")
def _autocomplete():
    query = request.args.get("query")
    if query is None:
        return "<b>400 Bad-Request:</b> No 'query' url parameter was provided."

    query = autocomplete(query)

    response = "<h3>Search Suggestion:</h3>\n\n"
    response += "\t\t\t<b>" + query + "</b>\n\n"

    results = search(query)

    for result in results:
        response += "<p class=\"search-result\">" + result["name"] + "</p><img src='/static/images/" + result["image"] + "'>\n\n"

    return response

if __name__ == "__main__":
    app.run()
