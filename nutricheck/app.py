import sys, os
sys.path.insert(0, os.path.dirname(__file__))

from flask import Flask, render_template, request, jsonify, redirect, url_for
import json, sqlite3, datetime

from data_processor import search_foods, get_filtered_df, get_food_nutrition
from rules import get_akg, evaluate_rules, calculate_totals, calculate_pct

app = Flask(__name__)
app.secret_key = 'nutricheck2026'

DB_PATH = os.path.join(os.path.dirname(__file__), 'data', 'results.db')

# ── Database setup ────────────────────────────────────────────────────────────
def init_db():
    con = sqlite3.connect(DB_PATH)
    cur = con.cursor()
    cur.execute('''CREATE TABLE IF NOT EXISTS results (
        id        INTEGER PRIMARY KEY AUTOINCREMENT,
        created_at TEXT,
        nama      TEXT,
        usia      INTEGER,
        gender    TEXT,
        grp       TEXT,
        foods_json TEXT,
        total_json TEXT,
        akg_json   TEXT,
        pct_json   TEXT,
        rules_json TEXT
    )''')
    con.commit(); con.close()

def save_result(nama, usia, gender, foods, total, akg, pct, rules_fired):
    con = sqlite3.connect(DB_PATH)
    cur = con.cursor()
    cur.execute('''INSERT INTO results
        (created_at,nama,usia,gender,grp,foods_json,total_json,akg_json,pct_json,rules_json)
        VALUES (?,?,?,?,?,?,?,?,?,?)''', (
        datetime.datetime.now().strftime('%Y-%m-%d %H:%M'),
        nama, usia, gender, akg['group'],
        json.dumps(foods), json.dumps(total), json.dumps(akg),
        json.dumps(pct), json.dumps(rules_fired)
    ))
    rid = cur.lastrowid
    con.commit(); con.close()
    return rid

def get_all_results():
    con = sqlite3.connect(DB_PATH)
    cur = con.cursor()
    cur.execute('SELECT id,created_at,nama,usia,gender,grp,pct_json,rules_json FROM results ORDER BY id DESC')
    rows = cur.fetchall()
    con.close()
    results = []
    for row in rows:
        pct = json.loads(row[6])
        rules = json.loads(row[7])
        statuses = list(set(r['status'] for r in rules))
        overall = 'optimal' if 'optimal' in statuses else \
                  ('baik' if 'baik' in statuses and 'defisiensi' not in statuses else \
                  ('lebih' if statuses == ['lebih'] else 'defisiensi'))
        results.append({
            'id': row[0], 'created_at': row[1], 'nama': row[2],
            'usia': row[3], 'gender': row[4], 'grp': row[5],
            'pct': pct, 'overall': overall,
            'n_defisiensi': sum(1 for r in rules if r['status']=='defisiensi'),
        })
    return results

def get_result_by_id(rid):
    con = sqlite3.connect(DB_PATH)
    cur = con.cursor()
    cur.execute('SELECT * FROM results WHERE id=?', (rid,))
    row = cur.fetchone(); con.close()
    if not row: return None
    return {
        'id': row[0], 'created_at': row[1], 'nama': row[2],
        'usia': row[3], 'gender': row[4], 'grp': row[5],
        'foods':  json.loads(row[6]),
        'total':  json.loads(row[7]),
        'akg':    json.loads(row[8]),
        'pct':    json.loads(row[9]),
        'rules':  json.loads(row[10]),
    }

def delete_result(rid):
    con = sqlite3.connect(DB_PATH)
    cur = con.cursor()
    cur.execute('DELETE FROM results WHERE id=?', (rid,))
    con.commit(); con.close()

# ── Routes ────────────────────────────────────────────────────────────────────
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/search')
def api_search():
    q    = request.args.get('q','')
    usia = int(request.args.get('usia', 25))
    results = search_foods(q, usia, limit=15)
    return jsonify(results)

@app.route('/api/food_info')
def api_food_info():
    name = request.args.get('name','')
    info = get_food_nutrition(name)
    return jsonify(info or {})

@app.route('/analyze', methods=['POST'])
def analyze():
    data = request.get_json()
    nama   = data.get('nama','Pengguna').strip() or 'Pengguna'
    usia   = int(data.get('usia', 25))
    gender = data.get('gender','L').upper()
    foods  = data.get('foods', [])  # [{name, porsi}, ...]

    if usia < 10 or usia > 80:
        return jsonify({'error': 'Usia harus antara 10–80 tahun'}), 400
    if gender not in ('L','P'):
        return jsonify({'error': 'Gender harus L atau P'}), 400
    if not foods:
        return jsonify({'error': 'Tambahkan minimal 1 makanan'}), 400

    akg = get_akg(usia, gender)
    if not akg:
        return jsonify({'error': 'Kelompok umur tidak valid'}), 400

    total, food_details = calculate_totals(foods)
    pct   = calculate_pct(total, akg)
    rules = evaluate_rules(total, akg)

    # Get food recommendations for deficient nutrients
    from data_processor import get_top_foods
    recs = {}
    for rule in rules:
        if rule['status'] == 'defisiensi' and rule.get('nutrient_col'):
            col = rule['nutrient_col']
            if col not in recs:
                top = get_top_foods(col, usia, n=5)
                recs[col] = [{'name': t['name'], 'val': round(t[col],1)} for t in top]

    rid = save_result(nama, usia, gender, food_details, total, akg, pct, rules)
    return jsonify({'result_id': rid, 'redirect': f'/result/{rid}'})

@app.route('/result/<int:rid>')
def result(rid):
    data = get_result_by_id(rid)
    if not data:
        return redirect('/')

    # Build recommendations
    from data_processor import get_top_foods
    recs = {}
    for rule in data['rules']:
        if rule['status'] == 'defisiensi' and rule.get('nutrient_col'):
            col = rule['nutrient_col']
            if col not in recs:
                top = get_top_foods(col, data['usia'], n=5)
                recs[col] = [{'name': t['name'], 'val': round(t[col],1)} for t in top]

    data['recs'] = recs
    return render_template('result.html', data=data)

@app.route('/history')
def history():
    results = get_all_results()
    return render_template('history.html', results=results)

@app.route('/history/delete/<int:rid>', methods=['POST'])
def delete(rid):
    delete_result(rid)
    return redirect('/history')

@app.route('/history/<int:rid>')
def history_detail(rid):
    return redirect(f'/result/{rid}')

if __name__ == '__main__':
    init_db()
    print('NutriCheck berjalan di http://localhost:5000')
    app.run(debug=True, port=5000)
