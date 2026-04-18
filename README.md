# City Bus Fleet Management – DBS Software App
## HW3 · Andrii Kulbaba

---

## How to Run

### 1. Install dependencies
```bash
pip install flask
```

### 2. Start the application
```bash
python app.py
```

### 3. Open in browser
```
http://127.0.0.1:5000
```

The app automatically creates `citybus.db` (SQLite) and seeds it with mock data on first run.

---

## Screenshot Checklist for the Report

### Step 7 – Forms (take BEFORE + AFTER screenshots for each)

| Action              | Form URL                  | SQL         | Screenshot needed |
|---------------------|---------------------------|-------------|-------------------|
| Register new bus    | /form/register            | INSERT      | form UI + table before/after |
| Update maintenance  | /form/maintenance         | UPDATE      | form UI + record before/after |
| Delete bus          | /form/delete              | DELETE casc.| form UI + both tables before/after |

**Test values to use:**
- INSERT: VIN = `VIN00000000000004`, Electric, 2023, 11.5×2.5×3.0, C2, Active
- UPDATE: VIN = `VIN00000000000001`, Record = `M001`, new cost = `450.00`, INV = `INV-001-UPD`
- DELETE: VIN = `VIN00000000000001` (has 2 records → proves cascade)

### Step 8 – Reports (screenshot each report page)

| Report                        | URL                          |
|-------------------------------|------------------------------|
| Maintenance Cost Report       | /report/maintenance-cost     |
| Electric Fleet Capacity       | /report/electric-capacity    |
| Fleet Wheel Seasonality       | /report/wheel-seasonality    |

### Step 9 – Tests (verify these values in screenshots)

| Test | Expected Result |
|------|-----------------|
| INSERT VIN04 | Table shows 4 rows |
| UPDATE M001 cost | cost changes from $150.00 → $450.00 |
| DELETE VIN01 | Bus gone + M001, M002 cascade-deleted |
| Report 1 VIN01 | TotalCost = $350.00, NumberOfRecords = 2 |
| Report 2 VIN02 | TotalCapacity = 55 (40+15) |

---

## File Structure
```
citybus_app/
├── app.py              # Main Flask application
├── citybus.db          # SQLite database (auto-created)
├── requirements.txt
└── templates/
    ├── base.html
    ├── index.html
    ├── form_register.html      # Form 1 – INSERT
    ├── form_maintenance.html   # Form 2 – INSERT/UPDATE
    ├── form_delete.html        # Form 3 – DELETE (cascade)
    ├── report_maintenance_cost.html
    ├── report_electric_capacity.html
    └── report_wheel_seasonality.html
```

## Database Schema (3NF)
```sql
CapacityConfig (configCode PK, totalSeated, totalStanding, wheelchairCapacity)
CityBus        (VIN PK, powerType, manufacturedYear, length, width, height,
                configCode FK, fleetStatus)
BusMaintenanceRecord (VIN PK+FK, maintenanceRecordNumber PK,
                      maintenanceDate, description, cost, invoiceNumber)
Wheel          (wheelSerialNumber PK, model, seasonType, bus_VIN FK,
                treadWearPercentage)
```
