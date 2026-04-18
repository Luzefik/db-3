# 🚌 City Bus Fleet Management — Database System

**HW3 Software Application** · Author: **Andrii Kulbaba**

A full-stack web application for managing a city bus fleet. Built with **Python / Flask** and an **SQLite** relational database, the system provides data-entry forms for vehicle registration, maintenance logging, and bus decommissioning, as well as analytical reports that aggregate fleet costs, capacity, and wheel inventory.

---

## Table of Contents

- [Features](#features)
- [Technology Stack](#technology-stack)
- [Getting Started](#getting-started)
- [Project Structure](#project-structure)
- [Database Architecture](#database-architecture)
  - [Entity-Relationship Diagram](#entity-relationship-diagram)
  - [Table Descriptions](#table-descriptions)
  - [Normalization (3NF)](#normalization-3nf)
  - [Referential Integrity & Cascading Rules](#referential-integrity--cascading-rules)
  - [CHECK Constraints](#check-constraints)
  - [Seed Data](#seed-data)
- [Application Routes](#application-routes)
  - [Dashboard](#dashboard)
  - [Forms (Data Manipulation)](#forms-data-manipulation)
  - [Reports (Data Retrieval)](#reports-data-retrieval)
- [SQL Queries Reference](#sql-queries-reference)
- [Testing Checklist](#testing-checklist)

---

## Features

| Category | Capability |
|----------|-----------|
| **Data Entry** | Register new buses (INSERT), log / update maintenance records (INSERT / UPDATE), remove buses with cascading deletes (DELETE) |
| **Reports** | Maintenance cost aggregation per bus, electric-fleet capacity overview, wheel-seasonality & tread-wear analysis |
| **Validation** | VIN length check (17 chars), power-type enum constraint, season-type enum constraint, foreign-key enforcement |
| **UI** | Responsive sidebar navigation, flash-message feedback, color-coded badges, live SQL query display on every page |
| **Auto-Setup** | Database tables are created and seeded with mock data on first launch — no manual migration required |

---

## Technology Stack

| Layer | Technology |
|-------|-----------|
| **Backend** | Python 3, Flask ≥ 3.0 |
| **Database** | SQLite 3 (file-based, zero-config) |
| **Templating** | Jinja2 (via Flask) |
| **Frontend** | Vanilla HTML + CSS (no external frameworks) |
| **Styling** | Custom CSS in `base.html` — sidebar layout, card components, badge system, responsive forms |

---

## Getting Started

### 1. Install dependencies

```bash
pip install flask
```

> Or use the requirements file:
> ```bash
> pip install -r requirements.txt
> ```

### 2. Start the application

```bash
python app.py
```

### 3. Open in browser

```
http://127.0.0.1:5000
```

The app automatically creates `citybus.db` (SQLite) and seeds it with mock data on first run. Delete the `.db` file and restart to reset the database.

---

## Project Structure

```
citybus_app/
├── app.py                              # Flask application — routes, DB helpers, init logic
├── citybus.db                          # SQLite database file (auto-created on first run)
├── requirements.txt                    # Python dependencies (flask>=3.0.0)
├── README.md                           # This file
└── templates/
    ├── base.html                       # Master layout — sidebar navigation, CSS, flash messages
    ├── index.html                      # Dashboard — stats cards, operations table, schema overview
    ├── form_register.html              # Form 1 — Vehicle Registration (INSERT)
    ├── form_maintenance.html           # Form 2 — Maintenance Log (INSERT / UPDATE)
    ├── form_delete.html                # Form 3 — Remove Bus (DELETE with CASCADE)
    ├── report_maintenance_cost.html    # Report 1 — Maintenance cost aggregation
    ├── report_electric_capacity.html   # Report 2 — Electric fleet capacity & range
    └── report_wheel_seasonality.html   # Report 3 — Wheel seasonality & tread wear
```

---

## Database Architecture

The database is an **SQLite 3** file (`citybus.db`) managed entirely through the application. All table definitions, constraints, and seed data are executed inside the `init_db()` function in `app.py`. The schema consists of **4 tables** tied together by foreign-key relationships and is normalized to **Third Normal Form (3NF)**.

### Entity-Relationship Diagram

```
┌──────────────────────┐          ┌──────────────────────────────────┐
│   CapacityConfig     │          │           CityBus                │
│──────────────────────│          │──────────────────────────────────│
│ PK  configCode (TEXT)│◄─────────│ FK  configCode (TEXT)            │
│     totalSeated      │   1 : N  │ PK  VIN (TEXT, 17 chars)         │
│     totalStanding    │          │     powerType (Electric|Diesel|  │
│     wheelchairCapac. │          │                Hybrid)           │
└──────────────────────┘          │     manufacturedYear (INT)       │
                                  │     length (REAL)                │
                                  │     width  (REAL)                │
                                  │     height (REAL)                │
                                  │     fleetStatus (TEXT)           │
                                  └──────┬──────────────┬────────────┘
                                         │              │
                           1 : N         │              │  1 : N
                       (ON DELETE        │              │ (ON DELETE
                        CASCADE)         │              │  SET NULL)
                                         ▼              ▼
                  ┌──────────────────────────┐   ┌─────────────────────────┐
                  │  BusMaintenanceRecord    │   │         Wheel           │
                  │──────────────────────────│   │─────────────────────────│
                  │ PK,FK VIN (TEXT)         │   │ PK  wheelSerialNumber   │
                  │ PK    maintenanceRecord  │   │     model (TEXT)        │
                  │       Number (TEXT)      │   │     seasonType (Summer| │
                  │     maintenanceDate      │   │       Winter|All-Season)│
                  │     description (TEXT)   │   │ FK  bus_VIN (TEXT)      │
                  │     cost (REAL)          │   │     treadWearPercentage │
                  │     invoiceNumber (TEXT) │   │       (REAL, default 0) │
                  └──────────────────────────┘   └─────────────────────────┘
```

**Relationships:**

| From | To | Cardinality | Rule |
|------|----|-------------|------|
| `CapacityConfig.configCode` | `CityBus.configCode` | **1 : N** | A single configuration can be shared by many buses |
| `CityBus.VIN` | `BusMaintenanceRecord.VIN` | **1 : N** | A bus can have zero or many maintenance records; **ON DELETE CASCADE, ON UPDATE CASCADE** |
| `CityBus.VIN` | `Wheel.bus_VIN` | **1 : N** | A bus can have zero or many wheels; **ON DELETE SET NULL** (wheel survives as unassigned inventory) |

---

### Table Descriptions

#### 1. `CapacityConfig` — Passenger Capacity Profiles

Stores reusable seating/standing/wheelchair capacity templates that can be assigned to multiple buses.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `configCode` | TEXT | **PRIMARY KEY** | Unique identifier for the capacity profile (e.g. `C1`, `C2`) |
| `totalSeated` | INTEGER | NOT NULL | Number of seated passenger spots |
| `totalStanding` | INTEGER | NOT NULL | Number of standing passenger spots |
| `wheelchairCapacity` | INTEGER | NOT NULL | Number of wheelchair-accessible spots |

#### 2. `CityBus` — Fleet Vehicles

Central table representing every bus in the fleet. Each bus references a capacity configuration.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `VIN` | TEXT | **PRIMARY KEY**, `CHECK(length = 17)` | 17-character Vehicle Identification Number |
| `powerType` | TEXT | NOT NULL, `CHECK IN ('Electric','Diesel','Hybrid')` | Drivetrain type |
| `manufacturedYear` | INTEGER | NOT NULL | Year the bus was manufactured |
| `length` | REAL | NOT NULL | Bus body length in meters |
| `width` | REAL | NOT NULL | Bus body width in meters |
| `height` | REAL | NOT NULL | Bus body height in meters |
| `configCode` | TEXT | NOT NULL, **FOREIGN KEY** → `CapacityConfig` | References the capacity profile |
| `fleetStatus` | TEXT | NOT NULL, DEFAULT `'Active'` | Operational status (`Active`, `Inactive`, `Under Maintenance`) |

#### 3. `BusMaintenanceRecord` — Service History

Stores every maintenance event for a bus. Uses a **composite primary key** `(VIN, maintenanceRecordNumber)`.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `VIN` | TEXT | **PK (part 1)**, **FK** → `CityBus(VIN)` | Which bus was serviced |
| `maintenanceRecordNumber` | TEXT | **PK (part 2)** | Unique record ID within that bus (e.g. `M001`) |
| `maintenanceDate` | TEXT | NOT NULL | Date of service (ISO 8601 format) |
| `description` | TEXT | — | Free-text description of the work performed |
| `cost` | REAL | NOT NULL | Cost of the maintenance in USD |
| `invoiceNumber` | TEXT | — | Optional invoice reference |

> **Cascade behavior:** Deleting a bus automatically deletes all its maintenance records (`ON DELETE CASCADE`). Updating a bus VIN propagates to records (`ON UPDATE CASCADE`).

#### 4. `Wheel` — Tire Inventory

Tracks individual wheels/tires, optionally assigned to a bus.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `wheelSerialNumber` | TEXT | **PRIMARY KEY** | Unique serial number of the wheel |
| `model` | TEXT | NOT NULL | Manufacturer and model name |
| `seasonType` | TEXT | NOT NULL, `CHECK IN ('Summer','Winter','All-Season')` | Seasonal classification |
| `bus_VIN` | TEXT | **FK** → `CityBus(VIN)`, nullable | Bus the wheel is currently mounted on (`NULL` = in storage) |
| `treadWearPercentage` | REAL | NOT NULL, DEFAULT `0.0` | Wear percentage (0 = new, 100 = fully worn) |

> **Cascade behavior:** Deleting a bus sets `bus_VIN` to `NULL` (`ON DELETE SET NULL`), keeping the wheel in inventory as unassigned.

---

### Normalization (3NF)

The schema satisfies **Third Normal Form**:

| Normal Form | How It's Achieved |
|-------------|-------------------|
| **1NF** | Every column holds atomic values. No repeating groups or arrays. Each table has a well-defined primary key. |
| **2NF** | All non-key attributes are fully dependent on the *entire* primary key. In `BusMaintenanceRecord`, attributes like `cost` and `description` depend on both `VIN` and `maintenanceRecordNumber` together, not on either alone. |
| **3NF** | No transitive dependencies. Capacity data (seated, standing, wheelchair) is extracted into a separate `CapacityConfig` table rather than being stored directly on `CityBus`. This eliminates the transitive dependency `VIN → configCode → totalSeated`. |

**Why `CapacityConfig` is a separate table:**

If capacity fields were stored directly in `CityBus`, updating a capacity profile (e.g. changing the wheelchair count for type `C2`) would require modifying **every bus** with that config — risking update anomalies. The separate table ensures a single source of truth.

---

### Referential Integrity & Cascading Rules

Foreign-key enforcement is **explicitly enabled** on every connection via:

```python
conn.execute("PRAGMA foreign_keys = ON")
```

> **Note:** SQLite disables foreign keys by default. The `PRAGMA` must be executed on every new connection, which is handled inside the `get_db()` helper.

| FK Relationship | ON DELETE | ON UPDATE | Rationale |
|-----------------|-----------|-----------|-----------|
| `CityBus.configCode` → `CapacityConfig.configCode` | *(default: RESTRICT)* | *(default: RESTRICT)* | Cannot delete a capacity config that is in use |
| `BusMaintenanceRecord.VIN` → `CityBus.VIN` | **CASCADE** | **CASCADE** | Service history is meaningless without the bus |
| `Wheel.bus_VIN` → `CityBus.VIN` | **SET NULL** | *(default: RESTRICT)* | Wheels are valuable inventory; they survive bus removal |

---

### CHECK Constraints

| Table | Column | Constraint | Purpose |
|-------|--------|-----------|---------|
| `CityBus` | `VIN` | `CHECK(length(VIN) = 17)` | Enforces standard VIN length |
| `CityBus` | `powerType` | `CHECK(powerType IN ('Electric','Diesel','Hybrid'))` | Restricts to valid drivetrain types |
| `Wheel` | `seasonType` | `CHECK(seasonType IN ('Summer','Winter','All-Season'))` | Restricts to valid tire seasons |

---

### Seed Data

On first run, `init_db()` populates the database with sample data (only if tables are empty):

**CapacityConfig** (3 rows):

| configCode | totalSeated | totalStanding | wheelchairCapacity |
|------------|-------------|---------------|--------------------|
| C1 | 30 | 20 | 1 |
| C2 | 40 | 15 | 2 |
| C3 | 35 | 25 | 0 |

**CityBus** (3 rows):

| VIN | powerType | Year | Dimensions (L×W×H) | Config | Status |
|-----|-----------|------|---------------------|--------|--------|
| VIN00000000000001 | Diesel | 2015 | 12.0 × 2.5 × 3.2 | C1 | Active |
| VIN00000000000002 | Electric | 2020 | 10.5 × 2.5 × 3.0 | C2 | Active |
| VIN00000000000003 | Hybrid | 2018 | 11.0 × 2.5 × 3.1 | C3 | Active |

**BusMaintenanceRecord** (4 rows):

| VIN | Record # | Date | Description | Cost | Invoice |
|-----|----------|------|-------------|------|---------|
| ...0001 | M001 | 2021-05-10 | Engine check | $150.00 | INV-001 |
| ...0001 | M002 | 2022-08-15 | Brake replacement | $200.00 | INV-002 |
| ...0002 | M003 | 2023-01-20 | Battery service | $500.00 | INV-003 |
| ...0003 | M004 | 2023-06-05 | Hybrid system check | $320.00 | INV-004 |

**Wheel** (5 rows):

| Serial | Model | Season | Assigned Bus | Tread Wear % |
|--------|-------|--------|-------------|-------------|
| W001 | Michelin X | Summer | ...0001 | 15.0 |
| W002 | Bridgestone B | Winter | ...0001 | 25.0 |
| W003 | Continental C | Summer | ...0002 | 5.0 |
| W004 | Pirelli P | Winter | ...0003 | 30.0 |
| W005 | Goodyear G | All-Season | ...0002 | 10.0 |

---

## Application Routes

### Dashboard

| Route | Method | Description |
|-------|--------|-------------|
| `/` | GET | Home dashboard — displays fleet statistics (bus count, maintenance record count, wheel count), operations table with links to all forms/reports, and a live schema overview |

### Forms (Data Manipulation)

| Route | Methods | SQL Operation | Stakeholder | Description |
|-------|---------|--------------|-------------|-------------|
| `/form/register` | GET, POST | `INSERT INTO CityBus` | Operations Manager | Register a new bus — validates VIN (17 chars), power type, dimensions, capacity config. Shows current table state below the form. |
| `/form/maintenance` | GET, POST | `INSERT` / `UPDATE` on `BusMaintenanceRecord` | Maintenance Manager | Add a new maintenance record or update an existing one (identified by VIN + Record Number). Dual-button form with INSERT and UPDATE actions. |
| `/form/delete` | GET, POST | `DELETE FROM CityBus` (cascade) | Operations Manager | Select and delete a bus. Displays a count of linked maintenance records that will be cascade-deleted. Includes a JavaScript confirmation dialog. |

### Reports (Data Retrieval)

| Route | SQL Techniques | Stakeholder | Description |
|-------|---------------|-------------|-------------|
| `/report/maintenance-cost` | `LEFT JOIN`, `SUM()`, `COUNT()`, `GROUP BY`, `COALESCE`, `ORDER BY DESC` | Maintenance Manager | Aggregates total maintenance cost and record count per bus, ordered most-expensive first. Shows fleet-wide totals. |
| `/report/electric-capacity` | `INNER JOIN`, `WHERE` filter, computed column `(seated + standing)` | Operations Manager | Lists only electric buses with their seated, standing, total, and wheelchair capacity. Shows fleet average and max capacity. |
| `/report/wheel-seasonality` | `WHERE IS NOT NULL`, `ORDER BY` multi-column | Maintenance Manager | Groups all assigned wheels by season type (Summer / Winter / All-Season). Shows tread wear % with color-coded condition badges (Good / Fair / Replace). |

---

## SQL Queries Reference

### Form 1 — Vehicle Registration (INSERT)

```sql
INSERT INTO CityBus
  (VIN, powerType, manufacturedYear, length, width, height, configCode, fleetStatus)
VALUES (?, ?, ?, ?, ?, ?, ?, ?)
```

### Form 2 — Maintenance Log (INSERT)

```sql
INSERT INTO BusMaintenanceRecord
  (VIN, maintenanceRecordNumber, maintenanceDate, description, cost, invoiceNumber)
VALUES (?, ?, ?, ?, ?, ?)
```

### Form 2 — Maintenance Log (UPDATE)

```sql
UPDATE BusMaintenanceRecord
SET maintenanceDate = ?, description = ?, cost = ?, invoiceNumber = ?
WHERE VIN = ? AND maintenanceRecordNumber = ?
```

### Form 3 — Remove Bus (DELETE with CASCADE)

```sql
-- PRAGMA foreign_keys = ON  (set on every connection)
DELETE FROM CityBus WHERE VIN = ?
-- Automatically cascades to:
-- DELETE FROM BusMaintenanceRecord WHERE VIN = ?
-- UPDATE Wheel SET bus_VIN = NULL WHERE bus_VIN = ?
```

### Report 1 — Maintenance Cost Aggregation

```sql
SELECT cb.VIN,
       cb.powerType,
       COALESCE(SUM(bmr.cost), 0)            AS totalCost,
       COUNT(bmr.maintenanceRecordNumber)     AS numberOfRecords
FROM CityBus cb
LEFT JOIN BusMaintenanceRecord bmr ON cb.VIN = bmr.VIN
GROUP BY cb.VIN, cb.powerType
ORDER BY totalCost DESC
```

### Report 2 — Electric Fleet Capacity

```sql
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
```

### Report 3 — Wheel Seasonality

```sql
SELECT w.bus_VIN            AS busVIN,
       w.wheelSerialNumber,
       w.model,
       w.seasonType,
       w.treadWearPercentage
FROM Wheel w
WHERE w.bus_VIN IS NOT NULL
ORDER BY w.seasonType, w.bus_VIN
```

---

## Testing Checklist

### Forms (take BEFORE + AFTER screenshots)

| Action | Form URL | SQL | Test Values |
|--------|----------|-----|-------------|
| Register new bus | `/form/register` | INSERT | VIN = `VIN00000000000004`, Electric, 2023, 11.5 × 2.5 × 3.0, C2, Active |
| Update maintenance | `/form/maintenance` | UPDATE | VIN = `VIN00000000000001`, Record = `M001`, new cost = `450.00`, INV = `INV-001-UPD` |
| Delete bus | `/form/delete` | DELETE (cascade) | VIN = `VIN00000000000001` (has 2 records → proves cascade) |

### Reports (screenshot each)

| Report | URL |
|--------|-----|
| Maintenance Cost Report | `/report/maintenance-cost` |
| Electric Fleet Capacity | `/report/electric-capacity` |
| Fleet Wheel Seasonality | `/report/wheel-seasonality` |

### Expected Results

| Test | Expected Outcome |
|------|-----------------|
| INSERT VIN04 | CityBus table shows 4 rows |
| UPDATE M001 cost | Cost changes from $150.00 → $450.00 |
| DELETE VIN01 | Bus removed + M001, M002 cascade-deleted; wheels W001, W002 set to `bus_VIN = NULL` |
| Report 1 — VIN01 | totalCost = $350.00, numberOfRecords = 2 |
| Report 2 — VIN02 | totalCapacity = 55 (40 seated + 15 standing) |

---

## License

This project was developed as a homework assignment (HW3) for a Database Systems course.
