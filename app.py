from flask import Flask, render_template, request, redirect, url_for, flash, session
import sqlite3, os
from datetime import datetime, date

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'change-this-local-demo-key')
DB = os.path.join(os.path.dirname(__file__), 'workernexus.db')


def db():
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    return con


def init_db():
    con = db()
    con.executescript('''
    CREATE TABLE IF NOT EXISTS workers(id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, role TEXT NOT NULL, site TEXT NOT NULL, phone TEXT, status TEXT DEFAULT 'Active');
    CREATE TABLE IF NOT EXISTS sites(id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, location TEXT NOT NULL, supervisor TEXT, status TEXT DEFAULT 'Active');
    CREATE TABLE IF NOT EXISTS ppe(id INTEGER PRIMARY KEY AUTOINCREMENT, worker_id INTEGER NOT NULL, helmet TEXT, gloves TEXT, boots TEXT, vest TEXT, checked_on TEXT, FOREIGN KEY(worker_id) REFERENCES workers(id));
    CREATE TABLE IF NOT EXISTS incidents(id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT NOT NULL, site TEXT NOT NULL, severity TEXT NOT NULL, details TEXT, status TEXT DEFAULT 'Open', created_at TEXT NOT NULL);
    CREATE TABLE IF NOT EXISTS welfare(id INTEGER PRIMARY KEY AUTOINCREMENT, worker_name TEXT NOT NULL, category TEXT NOT NULL, details TEXT, status TEXT DEFAULT 'Pending', created_at TEXT NOT NULL);
    CREATE TABLE IF NOT EXISTS attendance(id INTEGER PRIMARY KEY AUTOINCREMENT, worker_id INTEGER NOT NULL, day TEXT NOT NULL, state TEXT NOT NULL, UNIQUE(worker_id,day), FOREIGN KEY(worker_id) REFERENCES workers(id));
    CREATE TABLE IF NOT EXISTS training(id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT NOT NULL, category TEXT NOT NULL, due_date TEXT, status TEXT DEFAULT 'Scheduled', notes TEXT);
    CREATE TABLE IF NOT EXISTS equipment(id INTEGER PRIMARY KEY AUTOINCREMENT, item TEXT NOT NULL, category TEXT NOT NULL, quantity INTEGER NOT NULL DEFAULT 1, condition TEXT DEFAULT 'Good', site TEXT, updated_at TEXT);
    CREATE TABLE IF NOT EXISTS tasks(id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT NOT NULL, site TEXT, assignee TEXT, priority TEXT DEFAULT 'Medium', due_date TEXT, status TEXT DEFAULT 'Pending', details TEXT);
    CREATE TABLE IF NOT EXISTS announcements(id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT NOT NULL, message TEXT NOT NULL, audience TEXT DEFAULT 'All', created_at TEXT);
    CREATE TABLE IF NOT EXISTS audit_log(id INTEGER PRIMARY KEY AUTOINCREMENT, action TEXT NOT NULL, detail TEXT, created_at TEXT NOT NULL);
    ''')
    if con.execute('SELECT COUNT(*) FROM workers').fetchone()[0] == 0:
        con.executemany('INSERT INTO workers(name,role,site,phone,status) VALUES(?,?,?,?,?)', [
            ('Aarav Patel','Mason','Riverfront Tower','9876543210','Active'),('Meera Shah','Safety Officer','Riverfront Tower','9876501234','Active'),('Rahul Parmar','Electrician','Green Heights','9898989898','Active'),('Isha Desai','Site Engineer','Green Heights','9825012345','Active'),('Vikram Solanki','Welder','Industrial Park','9876012345','On Leave'),('Nisha Joshi','Helper','Riverfront Tower','9812345678','Active')])
        con.executemany('INSERT INTO sites(name,location,supervisor,status) VALUES(?,?,?,?)', [
            ('Riverfront Tower','Ahmedabad','Meera Shah','Active'),('Green Heights','Vadodara','Isha Desai','Active'),('Industrial Park','Anand','Meera Shah','Active')])
        con.executemany('INSERT INTO ppe(worker_id,helmet,gloves,boots,vest,checked_on) VALUES(?,?,?,?,?,?)', [
            (1,'Compliant','Compliant','Compliant','Compliant',date.today().isoformat()),(2,'Compliant','Compliant','Compliant','Compliant',date.today().isoformat()),(3,'Compliant','Missing','Compliant','Compliant',date.today().isoformat()),(4,'Compliant','Compliant','Compliant','Missing',date.today().isoformat()),(5,'Missing','Compliant','Compliant','Compliant',date.today().isoformat()),(6,'Compliant','Compliant','Compliant','Compliant',date.today().isoformat())])
        con.executemany('INSERT INTO incidents(title,site,severity,details,status,created_at) VALUES(?,?,?,?,?,?)', [
            ('Missing safety gloves','Green Heights','Medium','Gloves missing during routine inspection.','Open',datetime.now().strftime('%Y-%m-%d %H:%M')),
            ('Loose electrical cable','Riverfront Tower','High','Cable found near a pedestrian access area.','In Review',datetime.now().strftime('%Y-%m-%d %H:%M'))])
        con.execute('INSERT INTO welfare(worker_name,category,details,status,created_at) VALUES(?,?,?,?,?)', ('Aarav Patel','Medical Support','Requested first-aid supplies.','Pending',datetime.now().strftime('%Y-%m-%d %H:%M')))
        con.executemany('INSERT INTO training(title,category,due_date,status,notes) VALUES(?,?,?,?,?)', [('Working at Height','Safety','2027-01-15','Scheduled','Harness and ladder safety'),('Fire Safety Basics','Emergency','2027-01-10','Completed','Extinguisher awareness')])
        con.executemany('INSERT INTO equipment(item,category,quantity,condition,site,updated_at) VALUES(?,?,?,?,?,?)', [('Safety helmets','PPE',45,'Good','Riverfront Tower',date.today().isoformat()),('Safety harnesses','PPE',12,'Needs Inspection','Green Heights',date.today().isoformat()),('First-aid kits','Medical',5,'Good','All sites',date.today().isoformat())])
        con.executemany('INSERT INTO tasks(title,site,assignee,priority,due_date,status,details) VALUES(?,?,?,?,?,?,?)', [('Inspect scaffolding','Riverfront Tower','Meera Shah','High','2027-01-05','Pending','Complete the weekly scaffolding checklist'),('Update worker records','Green Heights','Isha Desai','Low','2027-01-08','In Progress','Verify contact and role details')])
    con.commit(); con.close()

@app.context_processor
def common():
    return {'active_page': request.endpoint or 'dashboard'}

@app.route('/')
def dashboard():
    con = db()

    # Dashboard statistics
    stats = {
        'workers': con.execute(
            'SELECT COUNT(*) FROM workers'
        ).fetchone()[0],

        'sites': con.execute(
            'SELECT COUNT(*) FROM sites'
        ).fetchone()[0],

        'incidents': con.execute(
            "SELECT COUNT(*) FROM incidents WHERE status != 'Resolved'"
        ).fetchone()[0],

        'welfare': con.execute(
            "SELECT COUNT(*) FROM welfare WHERE status != 'Completed'"
        ).fetchone()[0]
    }

    # PPE compliance
    ppe_total = con.execute(
        'SELECT COUNT(*) FROM ppe'
    ).fetchone()[0]

    ppe_ok = con.execute(
        "SELECT COUNT(*) FROM ppe "
        "WHERE helmet='Compliant' AND gloves='Compliant'"
    ).fetchone()[0]

    ppe_rate = round((ppe_ok / ppe_total) * 100) if ppe_total else 0

    # Latest safety incidents
    incidents = con.execute(
        'SELECT * FROM incidents ORDER BY id DESC LIMIT 5'
    ).fetchall()

    # Latest registered workers
    workers = con.execute(
        'SELECT * FROM workers ORDER BY id DESC LIMIT 5'
    ).fetchall()

    con.close()

    return render_template(
        'dashboard.html',
        stats=stats,
        ppe_rate=ppe_rate,
        incidents=incidents,
        workers=workers
    )

@app.route('/workers', methods=['GET', 'POST'])
def workers():
    con = db()

    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        role = request.form.get('role', '').strip()
        site = request.form.get('site', '').strip()
        phone = request.form.get('phone', '').strip()
        status = request.form.get('status', 'Active')

        if not name or not role or not site:
            flash('Please fill in all required worker details.', 'error')
            con.close()
            return redirect(url_for('workers'))

        if status not in ['Active', 'On Leave']:
            status = 'Active'

        con.execute(
            '''
            INSERT INTO workers (name, role, site, phone, status)
            VALUES (?, ?, ?, ?, ?)
            ''',
            (name, role, site, phone, status)
        )

        con.commit()
        con.close()

        flash('Worker added successfully.', 'success')
        return redirect(url_for('workers'))

    # Search workers
    q = request.args.get('q', '').strip()

    rows = con.execute(
        '''
        SELECT *
        FROM workers
        WHERE name LIKE ?
           OR role LIKE ?
           OR site LIKE ?
        ORDER BY id DESC
        ''',
        (f'%{q}%', f'%{q}%', f'%{q}%')
    ).fetchall()

    con.close()

    return render_template(
        'workers.html',
        workers=rows,
        q=q
    )


@app.route('/workers/<int:worker_id>/delete', methods=['POST'])
def delete_worker(worker_id):
    con = db()

    con.execute(
        'DELETE FROM ppe WHERE worker_id=?',
        (worker_id,)
    )

    con.execute(
        'DELETE FROM attendance WHERE worker_id=?',
        (worker_id,)
    )

    con.execute(
        'DELETE FROM workers WHERE id=?',
        (worker_id,)
    )

    con.commit()
    con.close()

    flash('Worker record deleted.', 'success')
    return redirect(url_for('workers'))

@app.route('/sites', methods=['GET', 'POST'])
def sites():
    con = db()

    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        location = request.form.get('location', '').strip()
        supervisor = request.form.get('supervisor', '').strip()
        status = request.form.get('status', 'Active')

        if name and location and supervisor:
            con.execute(
                '''INSERT INTO sites
                (name, location, supervisor, status)
                VALUES (?, ?, ?, ?)''',
                (name, location, supervisor, status)
            )
            con.commit()
            flash('Work site added successfully.', 'success')
        else:
            flash('Please fill in all required fields.', 'error')

    rows = con.execute(
        'SELECT * FROM sites ORDER BY id DESC'
    ).fetchall()

    con.close()

    return render_template('sites.html', sites=rows)


@app.route('/sites/<int:site_id>/edit', methods=['POST'])
def edit_site(site_id):
    name = request.form.get('name', '').strip()
    location = request.form.get('location', '').strip()
    supervisor = request.form.get('supervisor', '').strip()
    status = request.form.get('status', 'Active')

    if not all([name, location, supervisor]):
        flash('All fields are required.', 'error')
        return redirect(url_for('sites'))

    con = db()

    con.execute(
        '''UPDATE sites
        SET name=?, location=?, supervisor=?, status=?
        WHERE id=?''',
        (name, location, supervisor, status, site_id)
    )

    con.commit()
    con.close()

    flash('Work site updated successfully.', 'success')
    return redirect(url_for('sites'))


@app.route('/sites/<int:site_id>/delete', methods=['POST'])
def delete_site(site_id):
    con = db()

    con.execute(
        'DELETE FROM sites WHERE id=?',
        (site_id,)
    )

    con.commit()
    con.close()

    flash('Work site deleted successfully.', 'success')
    return redirect(url_for('sites'))

@app.route('/safety', methods=['GET', 'POST'])
def safety():
    con = db()

    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        site = request.form.get('site', '').strip()
        severity = request.form.get('severity', 'Low')
        details = request.form.get('details', '').strip()

        allowed_severity = ['Low', 'Medium', 'High', 'Critical']

        if not title or not site or not details:
            flash('Please complete all incident details.', 'error')

        elif severity not in allowed_severity:
            flash('Invalid incident severity.', 'error')

        else:
            con.execute(
                '''INSERT INTO incidents
                (title, site, severity, details, status, created_at)
                VALUES (?, ?, ?, ?, ?, ?)''',
                (
                    title,
                    site,
                    severity,
                    details,
                    'Open',
                    datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                )
            )

            con.commit()
            flash('Safety incident recorded successfully.', 'success')

        con.close()
        return redirect(url_for('safety'))

    # Search and filtering
    q = request.args.get('q', '').strip()
    severity_filter = request.args.get('severity', '')
    status_filter = request.args.get('status', '')

    query = 'SELECT * FROM incidents WHERE 1=1'
    params = []

    if q:
        query += ' AND (title LIKE ? OR site LIKE ? OR details LIKE ?)'
        params.extend([f'%{q}%', f'%{q}%', f'%{q}%'])

    if severity_filter in ['Low', 'Medium', 'High', 'Critical']:
        query += ' AND severity = ?'
        params.append(severity_filter)

    if status_filter in ['Open', 'In Review', 'Resolved']:
        query += ' AND status = ?'
        params.append(status_filter)

    query += ' ORDER BY id DESC'

    rows = con.execute(query, params).fetchall()

    site_rows = con.execute(
        'SELECT name FROM sites ORDER BY name'
    ).fetchall()

    # Incident summary
    total = con.execute(
        'SELECT COUNT(*) FROM incidents'
    ).fetchone()[0]

    open_count = con.execute(
        "SELECT COUNT(*) FROM incidents WHERE status != 'Resolved'"
    ).fetchone()[0]

    critical_count = con.execute(
        """SELECT COUNT(*) FROM incidents
        WHERE severity IN ('High', 'Critical')
        AND status != 'Resolved'"""
    ).fetchone()[0]

    resolved_count = con.execute(
        "SELECT COUNT(*) FROM incidents WHERE status = 'Resolved'"
    ).fetchone()[0]

    con.close()

    return render_template(
        'safety.html',
        incidents=rows,
        sites=site_rows,
        q=q,
        severity_filter=severity_filter,
        status_filter=status_filter,
        total=total,
        open_count=open_count,
        critical_count=critical_count,
        resolved_count=resolved_count
    )


@app.route('/incidents/<int:item_id>/resolve', methods=['POST'])
def resolve_incident(item_id):
    con = db()

    result = con.execute(
        "UPDATE incidents SET status = 'Resolved' WHERE id = ?",
        (item_id,)
    )

    if result.rowcount:
        con.commit()
        flash('Incident marked as resolved.', 'success')
    else:
        flash('Incident record not found.', 'error')

    con.close()

    return redirect(url_for('safety'))

@app.route('/ppe', methods=['GET', 'POST'])
def ppe():
    con = db()

    if request.method == 'POST':
        wid = int(request.form['worker_id'])
        values = [
            request.form[x]
            for x in ('helmet', 'gloves', 'boots', 'vest')
        ]

        existing = con.execute(
            'SELECT id FROM ppe WHERE worker_id=?',
            (wid,)
        ).fetchone()

        if existing:
            con.execute(
                '''UPDATE ppe
                   SET helmet=?, gloves=?, boots=?, vest=?, checked_on=?
                   WHERE worker_id=?''',
                (*values, date.today().isoformat(), wid)
            )
        else:
            con.execute(
                '''INSERT INTO ppe
                   (worker_id, helmet, gloves, boots, vest, checked_on)
                   VALUES (?, ?, ?, ?, ?, ?)''',
                (wid, *values, date.today().isoformat())
            )

        con.commit()
        con.close()
        flash('PPE inspection saved successfully.', 'success')
        return redirect(url_for('ppe'))

    rows = con.execute(
        '''SELECT ppe.*, workers.name, workers.role
           FROM ppe
           JOIN workers ON workers.id = ppe.worker_id
           ORDER BY workers.name'''
    ).fetchall()

    people = con.execute(
        'SELECT id, name FROM workers'
    ).fetchall()

    con.close()
    return render_template(
        'ppe.html', records=rows, people=people, edit_record=None
    )


@app.route('/ppe/edit/<int:item_id>', methods=['GET', 'POST'])
def edit_ppe(item_id):
    con = db()

    if request.method == 'POST':
        wid = int(request.form['worker_id'])
        values = [
            request.form[x]
            for x in ('helmet', 'gloves', 'boots', 'vest')
        ]

        con.execute(
            '''UPDATE ppe
               SET worker_id=?, helmet=?, gloves=?, boots=?,
                   vest=?, checked_on=?
               WHERE id=?''',
            (wid, *values, date.today().isoformat(), item_id)
        )

        con.commit()
        con.close()
        flash('PPE inspection updated successfully.', 'success')
        return redirect(url_for('ppe'))

    edit_record = con.execute(
        'SELECT * FROM ppe WHERE id=?',
        (item_id,)
    ).fetchone()

    if edit_record is None:
        con.close()
        return redirect(url_for('ppe'))

    people = con.execute(
        'SELECT id, name FROM workers'
    ).fetchall()

    records = con.execute(
        '''SELECT ppe.*, workers.name, workers.role
           FROM ppe
           JOIN workers ON workers.id = ppe.worker_id
           ORDER BY workers.name'''
    ).fetchall()

    con.close()

    return render_template(
        'ppe.html',
        records=records,
        people=people,
        edit_record=edit_record
    )


@app.route('/ppe/delete/<int:item_id>', methods=['POST'])
def delete_ppe(item_id):
    con = db()

    con.execute(
        'DELETE FROM ppe WHERE id=?',
        (item_id,)
    )

    con.commit()
    con.close()

    flash('PPE inspection deleted successfully.', 'success')
    return redirect(url_for('ppe'))

@app.route('/welfare', methods=['GET', 'POST'])
def welfare():
    con = db()

    if request.method == 'POST':
        worker_name = request.form.get('worker_name', '').strip()
        category = request.form.get('category', '').strip()
        details = request.form.get('details', '').strip()

        allowed_categories = [
            'Medical Support',
            'Accommodation',
            'Transport',
            'Food Assistance',
            'Financial Assistance',
            'Workplace Concern',
            'Other'
        ]

        if not worker_name or not details or category not in allowed_categories:
            con.close()
            flash('Please provide valid worker and request details.', 'error')
            return redirect(url_for('welfare'))

        con.execute(
            '''INSERT INTO welfare
            (worker_name, category, details, status, created_at)
            VALUES (?, ?, ?, 'Pending', datetime('now', 'localtime'))''',
            (worker_name, category, details)
        )

        con.commit()
        con.close()

        flash('Worker welfare request submitted successfully.', 'success')
        return redirect(url_for('welfare'))

    rows = con.execute(
        'SELECT * FROM welfare ORDER BY id DESC'
    ).fetchall()

    con.close()

    return render_template('welfare.html', requests=rows)


@app.route('/welfare/<int:item_id>/complete', methods=['POST'])
def complete_welfare(item_id):
    con = db()

    result = con.execute(
        "UPDATE welfare SET status='Completed' WHERE id=? AND status!='Completed'",
        (item_id,)
    )

    if result.rowcount:
        con.commit()
        flash('Welfare request completed successfully.', 'success')
    else:
        flash('Request not found or already completed.', 'error')

    con.close()

    return redirect(url_for('welfare'))

@app.route('/reports')
def reports():
    con = db()

    def count(query):
        return con.execute(query).fetchone()[0]

    # Workforce
    workers = count("SELECT COUNT(*) FROM workers")
    active_workers = count(
        "SELECT COUNT(*) FROM workers WHERE status='Active'"
    )
    sites = count("SELECT COUNT(*) FROM sites")

    # Safety
    incidents = count("SELECT COUNT(*) FROM incidents")
    resolved = count(
        "SELECT COUNT(*) FROM incidents WHERE status='Resolved'"
    )
    open_incidents = count(
        "SELECT COUNT(*) FROM incidents WHERE status!='Resolved'"
    )
    high_priority = count(
        "SELECT COUNT(*) FROM incidents "
        "WHERE severity IN ('High','Critical') "
        "AND status!='Resolved'"
    )

    # Attendance
    attendance_total = count("SELECT COUNT(*) FROM attendance")
    present = count("SELECT COUNT(*) FROM attendance WHERE state='Present'")
    absent = count("SELECT COUNT(*) FROM attendance WHERE state='Absent'")
    late = count("SELECT COUNT(*) FROM attendance WHERE state='Late'")
    on_leave = count("SELECT COUNT(*) FROM attendance WHERE state='On Leave'")

    # Equipment
    equipment_total = count("SELECT COUNT(*) FROM equipment")
    equipment_good = count(
        "SELECT COUNT(*) FROM equipment WHERE condition='Good'"
    )
    equipment_damaged = count(
        "SELECT COUNT(*) FROM equipment WHERE condition='Damaged'"
    )
    equipment_inspection = count(
        "SELECT COUNT(*) FROM equipment WHERE condition='Needs Inspection'"
    )

    # Training
    training_total = count("SELECT COUNT(*) FROM training")
    training_completed = count(
        "SELECT COUNT(*) FROM training WHERE status='Completed'"
    )
    training_pending = count(
        "SELECT COUNT(*) FROM training WHERE status='Scheduled'"
    )
    training_progress = count(
        "SELECT COUNT(*) FROM training WHERE status='In Progress'"
    )

    # Tasks
    tasks_total = count("SELECT COUNT(*) FROM tasks")
    tasks_completed = count(
        "SELECT COUNT(*) FROM tasks WHERE status='Completed'"
    )
    tasks_pending = count(
        "SELECT COUNT(*) FROM tasks WHERE status='Pending'"
    )
    tasks_progress = count(
        "SELECT COUNT(*) FROM tasks WHERE status='In Progress'"
    )

    # Worker welfare
    welfare_total = count("SELECT COUNT(*) FROM welfare")
    welfare_completed = count(
        "SELECT COUNT(*) FROM welfare WHERE status='Completed'"
    )
    welfare_pending = count(
        "SELECT COUNT(*) FROM welfare WHERE status!='Completed'"
    )

    con.close()

    return render_template(
        'reports.html',
        workers=workers,
        active_workers=active_workers,
        sites=sites,
        incidents=incidents,
        resolved=resolved,
        open_incidents=open_incidents,
        high_priority=high_priority,
        attendance_total=attendance_total,
        present=present,
        absent=absent,
        late=late,
        on_leave=on_leave,
        equipment_total=equipment_total,
        equipment_good=equipment_good,
        equipment_damaged=equipment_damaged,
        equipment_inspection=equipment_inspection,
        training_total=training_total,
        training_completed=training_completed,
        training_pending=training_pending,
        training_progress=training_progress,
        tasks_total=tasks_total,
        tasks_completed=tasks_completed,
        tasks_pending=tasks_pending,
        tasks_progress=tasks_progress,
        welfare_total=welfare_total,
        welfare_completed=welfare_completed,
        welfare_pending=welfare_pending
    )

@app.route('/attendance', methods=['GET', 'POST'])
def attendance():
    con = db()

    allowed_states = ['Present', 'Absent', 'Late', 'On Leave']

    if request.method == 'POST':
        try:
            worker_id = int(request.form.get('worker_id', ''))
            attendance_day = request.form.get('day', '').strip()
            state = request.form.get('state', '').strip()

            # Validate date
            date.fromisoformat(attendance_day)

            if state not in allowed_states:
                raise ValueError("Invalid attendance status")

            # Verify that the worker is active
            worker = con.execute(
                "SELECT id FROM workers WHERE id=? AND status='Active'",
                (worker_id,)
            ).fetchone()

            if not worker:
                raise ValueError("Worker not found or inactive")

            # Save or update attendance
            con.execute(
                '''
                INSERT INTO attendance (worker_id, day, state)
                VALUES (?, ?, ?)
                ON CONFLICT(worker_id, day)
                DO UPDATE SET state=excluded.state
                ''',
                (worker_id, attendance_day, state)
            )

            con.commit()
            flash('Attendance saved successfully.', 'success')

        except (ValueError, TypeError):
            flash('Please select a valid worker, date and status.', 'error')

        finally:
            con.close()

        return redirect(url_for('attendance'))

    # Get filter values
    selected_day = request.args.get(
        'filter_day', date.today().isoformat()
    )

    search = request.args.get('q', '').strip()
    selected_state = request.args.get('filter_state', '').strip()

    if selected_state not in ['', *allowed_states]:
        selected_state = ''

    try:
        date.fromisoformat(selected_day)
    except ValueError:
        selected_day = date.today().isoformat()

    # Active workers for attendance marking
    people = con.execute(
        '''
        SELECT id, name
        FROM workers
        WHERE status='Active'
        ORDER BY name
        '''
    ).fetchall()

    # Daily attendance summary
    summary_row = con.execute(
        '''
        SELECT
            COUNT(*) AS total,
            SUM(CASE WHEN state='Present' THEN 1 ELSE 0 END),
            SUM(CASE WHEN state='Absent' THEN 1 ELSE 0 END),
            SUM(CASE WHEN state='Late' THEN 1 ELSE 0 END),
            SUM(CASE WHEN state='On Leave' THEN 1 ELSE 0 END)
        FROM attendance
        WHERE day=?
        ''',
        (selected_day,)
    ).fetchone()

    summary = {
        'total': summary_row[0] or 0,
        'present': summary_row[1] or 0,
        'absent': summary_row[2] or 0,
        'late': summary_row[3] or 0,
        'leave': summary_row[4] or 0
    }

    # Attendance history with search and filters
    query = '''
        SELECT attendance.*, workers.name, workers.role
        FROM attendance
        JOIN workers ON workers.id=attendance.worker_id
        WHERE attendance.day=?
    '''

    params = [selected_day]

    if search:
        query += ' AND workers.name LIKE ?'
        params.append('%' + search + '%')

    if selected_state:
        query += ' AND attendance.state=?'
        params.append(selected_state)

    query += ' ORDER BY attendance.id DESC'

    records = con.execute(query, params).fetchall()

    con.close()

    return render_template(
        'attendance.html',
        records=records,
        people=people,
        today=date.today().isoformat(),
        selected_day=selected_day,
        search=search,
        selected_state=selected_state,
        summary=summary,
        allowed_states=allowed_states
    )

# ==========================================
# TRAINING & CERTIFICATION MANAGEMENT
# ==========================================

@app.route('/training', methods=['GET', 'POST'])
def training():

    con = db()

    allowed_categories = [
        'Safety',
        'Equipment',
        'Emergency',
        'Compliance'
    ]

    allowed_statuses = [
        'Scheduled',
        'In Progress',
        'Completed'
    ]

    # Add new training programme
    if request.method == 'POST':

        title = request.form.get('title', '').strip()
        category = request.form.get('category', '').strip()
        due_date = request.form.get('due_date', '').strip()
        status = request.form.get('status', 'Scheduled').strip()
        notes = request.form.get('notes', '').strip()

        if not title or category not in allowed_categories or status not in allowed_statuses:
            con.close()
            flash('Please provide valid training information.', 'error')
            return redirect(url_for('training'))

        con.execute(
            '''INSERT INTO training
            (title, category, due_date, status, notes)
            VALUES (?, ?, ?, ?, ?)''',
            (title, category, due_date or None, status, notes)
        )

        con.commit()
        con.close()

        flash('Training programme added successfully.', 'success')
        return redirect(url_for('training'))

    # Search and filter options
    search = request.args.get('q', '').strip()
    selected_category = request.args.get('category', '').strip()
    selected_status = request.args.get('status', '').strip()

    # Fetch all records for dashboard summary
    all_records = con.execute(
        'SELECT * FROM training ORDER BY id DESC'
    ).fetchall()

    total = len(all_records)

    scheduled = sum(
        1 for r in all_records if r['status'] == 'Scheduled'
    )

    in_progress = sum(
        1 for r in all_records if r['status'] == 'In Progress'
    )

    completed = sum(
        1 for r in all_records if r['status'] == 'Completed'
    )

    today = date.today().isoformat()

    overdue = sum(
        1 for r in all_records
        if r['due_date']
        and r['due_date'] < today
        and r['status'] != 'Completed'
    )

    # Build filtered training history
    query = 'SELECT * FROM training WHERE 1=1'
    params = []

    if search:
        query += ' AND (title LIKE ? OR notes LIKE ?)'
        params.extend([f'%{search}%', f'%{search}%'])

    if selected_category in allowed_categories:
        query += ' AND category = ?'
        params.append(selected_category)

    if selected_status in allowed_statuses:
        query += ' AND status = ?'
        params.append(selected_status)

    query += ' ORDER BY id DESC'

    records = con.execute(query, params).fetchall()

    con.close()

    summary = {
        'total': total,
        'scheduled': scheduled,
        'in_progress': in_progress,
        'completed': completed,
        'overdue': overdue
    }

    return render_template(
        'training.html',
        records=records,
        summary=summary,
        search=search,
        selected_category=selected_category,
        selected_status=selected_status,
        allowed_categories=allowed_categories,
        allowed_statuses=allowed_statuses,
        today=today
    )


# Update training programme status
@app.route('/training/<int:item_id>/status', methods=['POST'])
def training_status(item_id):

    con = db()

    status = request.form.get('status', '').strip()

    allowed_statuses = [
        'Scheduled',
        'In Progress',
        'Completed'
    ]

    if status not in allowed_statuses:
        con.close()
        flash('Invalid training status.', 'error')
        return redirect(url_for('training'))

    result = con.execute(
        'UPDATE training SET status=? WHERE id=?',
        (status, item_id)
    )

    if result.rowcount:
        con.commit()
        flash('Training status updated successfully.', 'success')
    else:
        flash('Training programme not found.', 'error')

    con.close()

    return redirect(url_for('training'))

# ==========================================
# EQUIPMENT & INVENTORY MANAGEMENT
# ==========================================

@app.route('/equipment', methods=['GET', 'POST'])
def equipment():

    con = db()

    allowed_categories = [
        'PPE',
        'Medical',
        'Tools',
        'Other'
    ]

    allowed_conditions = [
        'Good',
        'Needs Inspection',
        'Damaged'
    ]

    # Add new equipment
    if request.method == 'POST':

        item = request.form.get('item', '').strip()
        category = request.form.get('category', '').strip()
        quantity_text = request.form.get('quantity', '1').strip()
        condition = request.form.get('condition', 'Good').strip()
        site = request.form.get('site', '').strip()

        try:
            quantity = int(quantity_text)
        except ValueError:
            quantity = -1

        if (
            not item
            or category not in allowed_categories
            or condition not in allowed_conditions
            or quantity < 0
        ):
            con.close()
            flash('Please enter valid equipment information.', 'error')
            return redirect(url_for('equipment'))

        con.execute(
            '''INSERT INTO equipment
            (item, category, quantity, condition, site, updated_at)
            VALUES (?, ?, ?, ?, ?, datetime('now', 'localtime'))''',
            (item, category, quantity, condition, site)
        )

        con.commit()
        con.close()

        flash('Equipment added successfully.', 'success')
        return redirect(url_for('equipment'))

    # Search and filter options
    search = request.args.get('q', '').strip()
    selected_category = request.args.get('category', '').strip()
    selected_condition = request.args.get('condition', '').strip()

    # Fetch all equipment for dashboard statistics
    all_records = con.execute(
        'SELECT * FROM equipment ORDER BY id DESC'
    ).fetchall()

    total_items = len(all_records)

    total_quantity = sum(
        r['quantity'] for r in all_records
    )

    good_quantity = sum(
        r['quantity'] for r in all_records
        if r['condition'] == 'Good'
    )

    inspection_quantity = sum(
        r['quantity'] for r in all_records
        if r['condition'] == 'Needs Inspection'
    )

    damaged_quantity = sum(
        r['quantity'] for r in all_records
        if r['condition'] == 'Damaged'
    )

    low_stock = sum(
        1 for r in all_records
        if 0 < r['quantity'] <= 5
    )

    # Apply search and filters
    query = 'SELECT * FROM equipment WHERE 1=1'
    params = []

    if search:
        query += ' AND (item LIKE ? OR site LIKE ?)'
        params.extend([
            f'%{search}%',
            f'%{search}%'
        ])

    if selected_category in allowed_categories:
        query += ' AND category = ?'
        params.append(selected_category)

    if selected_condition in allowed_conditions:
        query += ' AND condition = ?'
        params.append(selected_condition)

    query += ' ORDER BY id DESC'

    records = con.execute(query, params).fetchall()

    con.close()

    summary = {
        'total_items': total_items,
        'total_quantity': total_quantity,
        'good': good_quantity,
        'inspection': inspection_quantity,
        'damaged': damaged_quantity,
        'low_stock': low_stock
    }

    return render_template(
        'equipment.html',
        records=records,
        summary=summary,
        search=search,
        selected_category=selected_category,
        selected_condition=selected_condition,
        allowed_categories=allowed_categories,
        allowed_conditions=allowed_conditions
    )


# Update equipment condition
@app.route('/equipment/<int:item_id>/condition', methods=['POST'])
def equipment_condition(item_id):

    con = db()

    condition = request.form.get('condition', '').strip()

    allowed_conditions = [
        'Good',
        'Needs Inspection',
        'Damaged'
    ]

    if condition not in allowed_conditions:
        con.close()
        flash('Invalid equipment condition.', 'error')
        return redirect(url_for('equipment'))

    result = con.execute(
        '''UPDATE equipment
        SET condition = ?,
            updated_at = datetime('now', 'localtime')
        WHERE id = ?''',
        (condition, item_id)
    )

    if result.rowcount:
        con.commit()
        flash('Equipment condition updated successfully.', 'success')
    else:
        flash('Equipment record not found.', 'error')

    con.close()

    return redirect(url_for('equipment'))

@app.route('/tasks', methods=['GET', 'POST'])
def tasks():
    con = db()

    allowed_priorities = ['High', 'Medium', 'Low']
    allowed_statuses = ['Pending', 'In Progress', 'Completed']

    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        site = request.form.get('site', '').strip()
        assignee = request.form.get('assignee', '').strip()
        priority = request.form.get('priority', 'Medium')
        due_date = request.form.get('due_date', '').strip()
        status = request.form.get('status', 'Pending')
        details = request.form.get('details', '').strip()

        if not title:
            con.close()
            flash('Please enter a task title.', 'error')
            return redirect(url_for('tasks'))

        if priority not in allowed_priorities or status not in allowed_statuses:
            con.close()
            flash('Invalid priority or task status.', 'error')
            return redirect(url_for('tasks'))

        con.execute(
            '''INSERT INTO tasks
            (title, site, assignee, priority, due_date, status, details)
            VALUES (?, ?, ?, ?, ?, ?, ?)''',
            (title, site, assignee, priority, due_date, status, details)
        )

        con.commit()
        con.close()

        flash('Task created successfully.', 'success')
        return redirect(url_for('tasks'))

    # Search and filter options
    search = request.args.get('search', '').strip()
    selected_status = request.args.get('status', '').strip()
    selected_priority = request.args.get('priority', '').strip()

    query = 'SELECT * FROM tasks WHERE 1=1'
    params = []

    if search:
        query += ''' AND (
            title LIKE ? OR site LIKE ? OR assignee LIKE ?
        )'''
        term = f'%{search}%'
        params.extend([term, term, term])

    if selected_status in allowed_statuses:
        query += ' AND status = ?'
        params.append(selected_status)

    if selected_priority in allowed_priorities:
        query += ' AND priority = ?'
        params.append(selected_priority)

    query += '''
        ORDER BY
        CASE priority
            WHEN 'High' THEN 1
            WHEN 'Medium' THEN 2
            ELSE 3
        END,
        id DESC
    '''

    records = con.execute(query, params).fetchall()

    # Dashboard statistics
    total = con.execute(
        'SELECT COUNT(*) FROM tasks'
    ).fetchone()[0]

    pending = con.execute(
        "SELECT COUNT(*) FROM tasks WHERE status='Pending'"
    ).fetchone()[0]

    in_progress = con.execute(
        "SELECT COUNT(*) FROM tasks WHERE status='In Progress'"
    ).fetchone()[0]

    completed = con.execute(
        "SELECT COUNT(*) FROM tasks WHERE status='Completed'"
    ).fetchone()[0]

    high_priority = con.execute(
        "SELECT COUNT(*) FROM tasks WHERE priority='High' AND status!='Completed'"
    ).fetchone()[0]

    overdue = con.execute(
        """SELECT COUNT(*) FROM tasks
        WHERE due_date IS NOT NULL
        AND due_date != ''
        AND due_date < date('now','localtime')
        AND status != 'Completed'"""
    ).fetchone()[0]

    con.close()

    summary = {
        'total': total,
        'pending': pending,
        'in_progress': in_progress,
        'completed': completed,
        'high_priority': high_priority,
        'overdue': overdue
    }

    return render_template(
        'tasks.html',
        records=records,
        summary=summary,
        today=date.today().isoformat(),
        search=search,
        selected_status=selected_status,
        selected_priority=selected_priority
    )


@app.route('/tasks/<int:item_id>/status', methods=['POST'])
def task_status(item_id):
    allowed_statuses = ['Pending', 'In Progress', 'Completed']
    status = request.form.get('status', '').strip()

    if status not in allowed_statuses:
        flash('Invalid task status.', 'error')
        return redirect(url_for('tasks'))

    con = db()

    result = con.execute(
        'UPDATE tasks SET status=? WHERE id=?',
        (status, item_id)
    )

    if result.rowcount:
        con.commit()
        flash('Task status updated successfully.', 'success')
    else:
        flash('Task not found.', 'error')

    con.close()

    return redirect(url_for('tasks'))

# ---------------- ANNOUNCEMENTS ----------------

def ensure_announcement_columns(con):
    existing_columns = {
        row[1] for row in con.execute(
            'PRAGMA table_info(announcements)'
        ).fetchall()
    }

    new_columns = {
        'priority': "TEXT NOT NULL DEFAULT 'General'",
        'site': "TEXT DEFAULT ''",
        'publish_at': "TEXT DEFAULT ''",
        'expires_at': "TEXT DEFAULT ''"
    }

    for column, definition in new_columns.items():
        if column not in existing_columns:
            con.execute(
                f'ALTER TABLE announcements ADD COLUMN {column} {definition}'
            )

    con.commit()


@app.route('/announcements', methods=['GET', 'POST'])
def announcements():
    con = db()
    ensure_announcement_columns(con)

    allowed_audiences = [
        'All',
        'Workers',
        'Builders',
        'Safety Officers',
        'Supervisors'
    ]

    allowed_priorities = [
        'Emergency',
        'Important',
        'General'
    ]

    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        message = request.form.get('message', '').strip()
        audience = request.form.get('audience', 'All')
        priority = request.form.get('priority', 'General')
        site = request.form.get('site', '').strip()
        publish_at = request.form.get('publish_at', '').strip()
        expires_at = request.form.get('expires_at', '').strip()

        if (
            not title or not message
            or audience not in allowed_audiences
            or priority not in allowed_priorities
        ):
            con.close()
            flash('Please enter valid announcement details.', 'error')
            return redirect(url_for('announcements'))

        if publish_at and expires_at and expires_at < publish_at:
            con.close()
            flash('Expiry date cannot be before publication date.', 'error')
            return redirect(url_for('announcements'))

        con.execute(
            '''INSERT INTO announcements
            (title, message, audience, created_at,
             priority, site, publish_at, expires_at)
            VALUES (?, ?, ?, datetime('now','localtime'),
                    ?, ?, ?, ?)''',
            (
                title, message, audience,
                priority, site, publish_at, expires_at
            )
        )

        con.commit()
        con.close()

        flash('Announcement published successfully.', 'success')
        return redirect(url_for('announcements'))

    search = request.args.get('search', '').strip()
    selected_priority = request.args.get('priority', '').strip()
    selected_audience = request.args.get('audience', '').strip()
    selected_status = request.args.get('status', '').strip()

    query = '''
        SELECT * FROM (
            SELECT *,
            CASE
                WHEN publish_at IS NOT NULL
                     AND publish_at != ''
                     AND date(publish_at) > date('now','localtime')
                    THEN 'Scheduled'
                WHEN expires_at IS NOT NULL
                     AND expires_at != ''
                     AND date(expires_at) < date('now','localtime')
                    THEN 'Expired'
                ELSE 'Published'
            END AS publication_status
            FROM announcements
        ) WHERE 1=1
    '''

    params = []

    if search:
        query += ' AND (title LIKE ? OR message LIKE ? OR site LIKE ?)'
        term = f'%{search}%'
        params.extend([term, term, term])

    if selected_priority in allowed_priorities:
        query += ' AND priority=?'
        params.append(selected_priority)

    if selected_audience in allowed_audiences:
        query += ' AND audience=?'
        params.append(selected_audience)

    if selected_status in ['Published', 'Scheduled', 'Expired']:
        query += ' AND publication_status=?'
        params.append(selected_status)

    query += ' ORDER BY id DESC'

    records = con.execute(query, params).fetchall()

    con.close()

    return render_template(
        'announcements.html',
        records=records,
        search=search,
        selected_priority=selected_priority,
        selected_audience=selected_audience,
        selected_status=selected_status
    )


@app.route('/announcements/<int:item_id>/edit', methods=['POST'])
def edit_announcement(item_id):
    con = db()
    ensure_announcement_columns(con)

    title = request.form.get('title', '').strip()
    message = request.form.get('message', '').strip()
    audience = request.form.get('audience', 'All')
    priority = request.form.get('priority', 'General')
    site = request.form.get('site', '').strip()
    publish_at = request.form.get('publish_at', '').strip()
    expires_at = request.form.get('expires_at', '').strip()

    if (
        not title or not message
        or audience not in ['All', 'Workers', 'Builders',
                            'Safety Officers', 'Supervisors']
        or priority not in ['Emergency', 'Important', 'General']
    ):
        con.close()
        flash('Invalid announcement information.', 'error')
        return redirect(url_for('announcements'))

    if publish_at and expires_at and expires_at < publish_at:
        con.close()
        flash('Expiry date cannot be before publication date.', 'error')
        return redirect(url_for('announcements'))

    result = con.execute(
        '''UPDATE announcements
        SET title=?, message=?, audience=?, priority=?,
            site=?, publish_at=?, expires_at=?
        WHERE id=?''',
        (
            title, message, audience, priority,
            site, publish_at, expires_at, item_id
        )
    )

    if result.rowcount:
        con.commit()
        flash('Announcement updated successfully.', 'success')
    else:
        flash('Announcement not found.', 'error')

    con.close()
    return redirect(url_for('announcements'))


@app.route('/announcements/<int:item_id>/delete', methods=['POST'])
def delete_announcement(item_id):
    con = db()

    result = con.execute(
        'DELETE FROM announcements WHERE id=?',
        (item_id,)
    )

    if result.rowcount:
        con.commit()
        flash('Announcement deleted successfully.', 'success')
    else:
        flash('Announcement not found.', 'error')

    con.close()

    return redirect(url_for('announcements'))

@app.route('/export/<kind>')
def export_csv(kind):
    import csv, io
    allowed={'workers':('workers',['id','name','role','site','phone','status']),'incidents':('incidents',['id','title','site','severity','details','status','created_at']),'attendance':('attendance',['id','worker_id','day','state']),'equipment':('equipment',['id','item','category','quantity','condition','site','updated_at'])}
    if kind not in allowed: return 'Unknown export type',404
    table,cols=allowed[kind]; con=db(); rows=con.execute(f'SELECT {",".join(cols)} FROM {table} ORDER BY id DESC').fetchall(); con.close()
    output=io.StringIO(); writer=csv.writer(output); writer.writerow(cols); writer.writerows([tuple(r) for r in rows])
    from flask import Response
    return Response(output.getvalue(), mimetype='text/csv', headers={'Content-Disposition':f'attachment; filename=workernexus_{kind}.csv'})

@app.route('/health')
def health():
    return {'application':'WorkerNexus','status':'ok','mode':'local development','timestamp':datetime.now().isoformat()}

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':

        username = request.form.get('username', '').strip()
        role = request.form.get('role', 'Administrator')

        if not username:
            flash('Please enter your display name.', 'error')
            return redirect(url_for('login'))

        allowed_roles = ['Administrator', 'Builder', 'Worker']

        if role not in allowed_roles:
            role = 'Administrator'

        session['user'] = username
        session['role'] = role

        flash('Welcome to WorkerNexus! Login successful.', 'success')

        return redirect(url_for('dashboard'))

    return render_template('login.html')

@app.route('/logout')
def logout(): session.clear(); flash('You have logged out.','success'); return redirect(url_for('login'))

if __name__=='__main__':
    init_db()
    app.run(debug=True)
