from flask import Flask, render_template, request
from functions import search_restaurants


app = Flask(__name__)

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/results", methods=["POST"])

def results():
    zipcode = request.form["zipcode"]
    mood = request.form["mood"]

    if not zipcode.isdigit() or len(zipcode) != 5:
        error = "Please enter a valid 5-digit ZIP code."
        return render_template("index.html", error=error)

    try:
        restaurants = search_restaurants(zipcode, mood)
    except Exception:
        error = "Unable to retrieve restaurant recommendations right now. Please try again."
        return render_template("index.html", error=error)

    if not restaurants:
        error = "No restaurants found. Try another ZIP code or mood."
        return render_template("index.html", error=error)

    return render_template("results.html", restaurants=restaurants)

    

if __name__ == "__main__":
    app.run(debug=True)