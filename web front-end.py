from flask import Flask, request
import psycopg2

app = Flask(__name__)

def get_conn():
    return psycopg2.connect(
        host="localhost",
        database="Homework3",
        user="postgres",
        password=""
    )

@app.route("/")
def home():

    return """
    <h1>Flight Search</h1>

    <form action="/search" method="get">

    Source airport:
    <input name="source">

    <br><br>

    Destination airport:
    <input name="dest">

    <br><br>

    Start date:
    <input name="start">

    <br><br>

    End date:
    <input name="end">

    <br><br>

    <button type="submit">
    Search flights
    </button>

    </form>
    """


@app.route("/search")
def search():

    source = request.args.get("source")
    dest = request.args.get("dest")
    start = request.args.get("start")
    end = request.args.get("end")

    conn = get_conn()
    cur = conn.cursor()

    cur.execute("""
        SELECT
            f.flight_number,
            f.departure_date,
            s.origin_code,
            s.dest_code,
            s.departure_time
        FROM Flight f
        JOIN FlightService s
        ON f.flight_number = s.flight_number
        WHERE
            s.origin_code = %s
            AND s.dest_code = %s
            AND f.departure_date >= %s
            AND f.departure_date <= %s
    """, (source, dest, start, end))

    rows = cur.fetchall()

    cur.close()
    conn.close()

    html = "<h2>Flights</h2>"

    if not rows:
        html += "No flights found.<br><br><a href='/'>Back</a>"
        return html

    for r in rows:
        flight = r[0]
        date = r[1]
        origin = r[2]
        dest_code = r[3]
        depart_time = r[4]

        html += f"""
        <a href="/seats?flight={flight}&date={date}">
        Flight {flight} | Date: {date} | {origin} → {dest_code} | Departure: {depart_time}
        </a>
        <br>
        """

    html += "<br><a href='/'>Back</a>"
    return html


@app.route("/seats")
def seats():

    flight = request.args.get("flight")
    date = request.args.get("date")

    conn = get_conn()
    cur = conn.cursor()

    sql = """
    SELECT A.capacity,
           COUNT(B.pid)
    FROM Flight F
    JOIN Aircraft A
      ON F.plane_type = A.plane_type
    LEFT JOIN Booking B
      ON B.flight_number = F.flight_number
     AND B.departure_date = F.departure_date
    WHERE F.flight_number = %s
      AND F.departure_date = %s
    GROUP BY A.capacity
    """

    cur.execute(sql, (flight, date))

    row = cur.fetchone()

    cur.close()
    conn.close()

    if row is None:
        return f"""
        <h2>Flight {flight} on {date}</h2>
        No data found.
        <br><br>
        <a href="/">Back</a>
        """

    capacity = row[0]
    booked = row[1]
    available = capacity - booked

    return f"""
    <h2>Flight {flight} on {date}</h2>

    Capacity: {capacity}<br>
    Booked: {booked}<br>
    Available seats: {available}

    <br><br>
    <a href="/">Back</a>
    """



app.run(debug=True)