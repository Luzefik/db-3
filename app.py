"""
City Bus Fleet Management - Database System
HW3 Software Application
Author: Andrii Kulbaba
"""

from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3
import os

app = Flask(__name__)
app.secret_key = 'citybus_hw3_secret'
app.jinja_env.filters['enumerate'] = enumerate
DB_PATH = os.path.join(os.path.dirname(__file__), 'citybus.db')


# ──────────────────────────────────────────────
# DB HELPERS
# ──────────────────────────────────────────────

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    conn = get_db()
    c = conn.cursor()
    c.executescript('''
        CREATE TABLE IF NOT EXISTS CapacityConfig (
            configCode        TEXT PRIMARY KEY,
            totalSeated       INTEGER NOT NULL,
            totalStanding     INTEGER NOT NULL,
            wheelchairCapacity INTEGER NOT NULL
        );

        CREATE TABLE IF NOT EXISTS CityBus (
            VIN               TEXT PRIMARY KEY CHECK(length(VIN) = 17),
            powerType         TEXT NOT NULL CHECK(powerType IN ('Electric','Diesel','Hybrid')),
            manufacturedYear  INTEGER NOT NULL,
            length            REAL NOT NULL,
            width             REAL NOT NULL,
            height            REAL NOT NULL,
            configCode        TEXT NOT NULL,
            fleetStatus       TEXT NOT NULL DEFAULT 'Active',
            FOREIGN KEY (configCode) REFERENCES CapacityConfig(configCode)
        );

        CREATE TABLE IF NOT EXISTS BusMaintenanceRecord (
            VIN                     TEXT NOT NULL,
            maintenanceRecordNumber TEXT NOT NULL,
            maintenanceDate         TEXT NOT NULL,
            description             TEXT,
            cost                    REAL NOT NULL,
            invoiceNumber           TEXT,
            PRIMARY KEY (VIN, maintenanceRecordNumber),
            FOREIGN KEY (VIN) REFERENCES CityBus(VIN) ON DELETE CASCADE ON UPDATE CASCADE
        );

        CREATE TABLE IF NOT EXISTS Wheel (
            wheelSerialNumber    TEXT PRIMARY KEY,
            model                TEXT NOT NULL,
            seasonType           TEXT NOT NULL CHECK(seasonType IN ('Summer','Winter','All-Season')),
            bus_VIN              TEXT,
            treadWearPercentage  REAL NOT NULL DEFAULT 0.0,
            FOREIGN KEY (bus_VIN) REFERENCES CityBus(VIN) ON DELETE SET NULL
        );
    ''')

    # Seed mock data only once
    c.execute("SELECT COUNT(*) FROM CapacityConfig")
    if c.fetchone()[0] == 0:
        c.executescript('''
            INSERT INTO CapacityConfig VALUES ('C1', 30, 20, 1);
            INSERT INTO CapacityConfig VALUES ('C2', 40, 15, 2);
            INSERT INTO CapacityConfig VALUES ('C3', 35, 25, 0);

            INSERT INTO CityBus VALUES
                ('VIN00000000000001','Diesel',  2015, 12.0, 2.5, 3.2, 'C1', 'Active'),
                ('VIN00000000000002','Electric',2020, 10.5, 2.5, 3.0, 'C2', 'Active'),
                ('VIN00000000000003','Hybrid',  2018, 11.0, 2.5, 3.1, 'C3', 'Active');

            INSERT INTO BusMaintenanceRecord VALUES
                ('VIN00000000000001','M001','2021-05-10','Engine check',        150.00,'INV-001'),
                ('VIN00000000000001','M002','2022-08-15','Brake replacement',   200.00,'INV-002'),
                ('VIN00000000000002','M003','2023-01-20','Battery service',     500.00,'INV-003'),
                ('VIN00000000000003','M004','2023-06-05','Hybrid system check', 320.00,'INV-004');

            INSERT INTO Wheel VALUES
                ('W001','Michelin X',    'Summer',     'VIN00000000000001', 15.0),
                ('W002','Bridgestone B', 'Winter',     'VIN00000000000001', 25.0),
                ('W003','Continental C', 'Summer',     'VIN00000000000002',  5.0),
                ('W004','Pirelli P',     'Winter',     'VIN00000000000003', 30.0),
                ('W005','Goodyear G',    'All-Season', 'VIN00000000000002', 10.0);
        ''')
    conn.commit()
    conn.close()


# ──────────────────────────────────────────────
# INDEX
# ──────────────────────────────────────────────

@app.route('/')
def index():
    conn = get_db()
    buses = conn.execute("SELECT COUNT(*) as n FROM CityBus").fetchone()['n']
    records = conn.execute("SELECT COUNT(*) as n FROM BusMaintenanceRecord").fetchone()['n']
    wheels = conn.execute("SELECT COUNT(*) as n FROM Wheel").fetchone()['n']
    conn.close()
    return render_template('index.html', buses=buses, records=records, wheels=wheels)


# ══════════════════════════════════════════════
# FORM 1 – INSERT: Vehicle Registration
# ══════════════════════════════════════════════

@app.route('/form/register', methods=['GET', 'POST'])
def form_register():
    conn = get_db()
    configs = conn.execute("SELECT configCode FROM CapacityConfig").fetchall()

    if request.method == 'POST':
        vin   = request.form['vin'].strip().upper()
        ptype = request.form['powerType']
        year  = request.form['manufacturedYear']
        length = request.form['length']
        width  = request.form['width']
        height = request.form['height']
        config = request.form['configCode']
        status = request.form.get('fleetStatus', 'Active')

        try:
            conn.execute(
                """INSERT INTO CityBus
                   (VIN, powerType, manufacturedYear, length, width, height, configCode, fleetStatus)
                   VALUES (?,?,?,?,?,?,?,?)""",
                (vin, ptype, int(year), float(length), float(width), float(height), config, status)
            )
            conn.commit()
            flash(f'Bus {vin} registered successfully!', 'success')
            return redirect(url_for('form_register'))
        except Exception as e:
            flash(f'Error: {e}', 'danger')

    buses = conn.execute("SELECT * FROM CityBus ORDER BY VIN").fetchall()
    conn.close()
    return render_template('form_register.html', configs=configs, buses=buses)


# ══════════════════════════════════════════════
# FORM 2 – UPDATE: Maintenance Log
# ══════════════════════════════════════════════

@app.route('/form/maintenance', methods=['GET', 'POST'])
def form_maintenance():
    conn = get_db()

    if request.method == 'POST':
        vin    = request.form['vin'].strip().upper()
        recnum = request.form['maintenanceRecordNumber'].strip()
        date   = request.form['maintenanceDate']
        desc   = request.form['description']
        cost   = request.form['cost']
        inv    = request.form['invoiceNumber'].strip()
        action = request.form.get('action', 'insert')

        try:
            if action == 'insert':
                conn.execute(
                    """INSERT INTO BusMaintenanceRecord
                       (VIN, maintenanceRecordNumber, maintenanceDate, description, cost, invoiceNumber)
                       VALUES (?,?,?,?,?,?)""",
                    (vin, recnum, date, desc, float(cost), inv)
                )
                flash(f'Record {recnum} added for bus {vin}.', 'success')
            else:  # update
                conn.execute(
                    """UPDATE BusMaintenanceRecord
                       SET maintenanceDate=?, description=?, cost=?, invoiceNumber=?
                       WHERE VIN=? AND maintenanceRecordNumber=?""",
                    (date, desc, float(cost), inv, vin, recnum)
                )
                flash(f'Record {recnum} updated for bus {vin}.', 'success')
            conn.commit()
            return redirect(url_for('form_maintenance'))
        except Exception as e:
            flash(f'Error: {e}', 'danger')

    records = conn.execute(
        """SELECT bmr.*, cb.powerType
           FROM BusMaintenanceRecord bmr
           JOIN CityBus cb ON bmr.VIN = cb.VIN
           ORDER BY bmr.VIN, bmr.maintenanceRecordNumber"""
    ).fetchall()
    buses = conn.execute("SELECT VIN FROM CityBus ORDER BY VIN").fetchall()
    conn.close()
    return render_template('form_maintenance.html', records=records, buses=buses)


# ══════════════════════════════════════════════
# FORM 3 – DELETE: Remove Bus (cascade)
# ══════════════════════════════════════════════

@app.route('/form/delete', methods=['GET', 'POST'])
def form_delete():
    conn = get_db()

    if request.method == 'POST':
        vin = request.form['vin'].strip().upper()
        try:
            # Show what will be cascade-deleted BEFORE deletion
            n_rec = conn.execute(
                "SELECT COUNT(*) as n FROM BusMaintenanceRecord WHERE VIN=?", (vin,)
            ).fetchone()['n']
            conn.execute("DELETE FROM CityBus WHERE VIN=?", (vin,))
            conn.commit()
            flash(
                f'Bus {vin} deleted. '
                f'{n_rec} maintenance record(s) cascade-deleted automatically.',
                'warning'
            )
            return redirect(url_for('form_delete'))
        except Exception as e:
            flash(f'Error: {e}', 'danger')

    buses = conn.execute(
        """SELECT cb.*, COUNT(bmr.maintenanceRecordNumber) as rec_count
           FROM CityBus cb
           LEFT JOIN BusMaintenanceRecord bmr ON cb.VIN = bmr.VIN
           GROUP BY cb.VIN ORDER BY cb.VIN"""
    ).fetchall()
    conn.close()
    return render_template('form_delete.html', buses=buses)


# ══════════════════════════════════════════════
# REPORT 1 – Maintenance Cost Report
# ══════════════════════════════════════════════

@app.route('/report/maintenance-cost')
def report_maintenance_cost():
    """
    SQL:
        SELECT cb.VIN,
               cb.powerType,
               SUM(bmr.cost)                     AS totalCost,
               COUNT(bmr.maintenanceRecordNumber) AS numberOfRecords
        FROM CityBus cb
        LEFT JOIN BusMaintenanceRecord bmr ON cb.VIN = bmr.VIN
        GROUP BY cb.VIN, cb.powerType
        ORDER BY totalCost DESC
    """
    conn = get_db()
    rows = conn.execute("""
        SELECT cb.VIN,
               cb.powerType,
               COALESCE(SUM(bmr.cost), 0)                     AS totalCost,
               COUNT(bmr.maintenanceRecordNumber)              AS numberOfRecords
        FROM CityBus cb
        LEFT JOIN BusMaintenanceRecord bmr ON cb.VIN = bmr.VIN
        GROUP BY cb.VIN, cb.powerType
        ORDER BY totalCost DESC
    """).fetchall()
    conn.close()
    return render_template('report_maintenance_cost.html', rows=rows)


# ══════════════════════════════════════════════
# REPORT 2 – Electric Fleet Capacity & Range
# ══════════════════════════════════════════════

@app.route('/report/electric-capacity')
def report_electric_capacity():
    """
    SQL:
        SELECT cb.VIN,
               cc.totalSeated,
               cc.totalStanding,
               (cc.totalSeated + cc.totalStanding) AS totalCapacity,
               cc.wheelchairCapacity,
               cb.fleetStatus
        FROM CityBus cb
        JOIN CapacityConfig cc ON cb.configCode = cc.configCode
        WHERE cb.powerType = 'Electric'
        ORDER BY cb.VIN
    """
    conn = get_db()
    rows = conn.execute("""
        SELECT cb.VIN,
               cc.totalSeated,
               cc.totalStanding,
               (cc.totalSeated + cc.totalStanding) AS totalCapacity,
               cc.wheelchairCapacity,
               cb.fleetStatus
        FROM CityBus cb
        JOIN CapacityConfig cc ON cb.configCode = cc.configCode
        WHERE cb.powerType = 'Electric'
        ORDER BY cb.VIN
    """).fetchall()
    conn.close()
    return render_template('report_electric_capacity.html', rows=rows)


# ══════════════════════════════════════════════
# REPORT 3 – Fleet Wheel Seasonality Report
# ══════════════════════════════════════════════

@app.route('/report/wheel-seasonality')
def report_wheel_seasonality():
    """
    SQL:
        SELECT w.bus_VIN   AS busVIN,
               w.wheelSerialNumber,
               w.model,
               w.seasonType,
               w.treadWearPercentage
        FROM Wheel w
        WHERE w.bus_VIN IS NOT NULL
        ORDER BY w.seasonType, w.bus_VIN
    """
    conn = get_db()
    rows = conn.execute("""
        SELECT w.bus_VIN            AS busVIN,
               w.wheelSerialNumber,
               w.model,
               w.seasonType,
               w.treadWearPercentage
        FROM Wheel w
        WHERE w.bus_VIN IS NOT NULL
        ORDER BY w.seasonType, w.bus_VIN
    """).fetchall()

    # Group by season for display
    seasons = {}
    for r in rows:
        s = r['seasonType']
        if s not in seasons:
            seasons[s] = []
        seasons[s].append(r)
    conn.close()
    return render_template('report_wheel_seasonality.html', seasons=seasons, rows=rows)


# ──────────────────────────────────────────────
if __name__ == '__main__':
    init_db()
    print("\n✅  City Bus DBS running at: http://127.0.0.1:5000\n")
    app.run(debug=True, port=5000)
