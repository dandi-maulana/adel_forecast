import os, sqlite3, json
import pandas as pd
import numpy as np
from flask import Flask, render_template, jsonify, request
from prophet import Prophet
from sklearn.metrics import mean_squared_error, mean_absolute_percentage_error
from datetime import datetime

app = Flask(__name__)
DB_NAME = 'history.db'

# --- 1. KONFIGURASI DATABASE ---
def get_db_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    c = conn.cursor()
    # Tabel Riwayat (Menyimpan hasil testing)
    c.execute('''CREATE TABLE IF NOT EXISTS history 
                 (id INTEGER PRIMARY KEY AUTOINCREMENT, 
                  date TEXT, model TEXT, source TEXT, rmse REAL, mape REAL, full_data TEXT)''')
    
    # Tabel Visitors (Data Pengunjung Harian)
    c.execute('''CREATE TABLE IF NOT EXISTS visitors 
                 (id INTEGER PRIMARY KEY AUTOINCREMENT, 
                  date TEXT UNIQUE, 
                  visits INTEGER)''')
    conn.commit()
    conn.close()

init_db()

# --- 2. LOGIKA ALGORITMA (PROPHET & SMA) ---
def prophet_fitness(params, train_df, test_df):
    cp, sp = params
    cp = np.clip(cp, 0.001, 0.5)
    sp = np.clip(sp, 0.01, 10.0)

    model = Prophet(changepoint_prior_scale=cp, seasonality_prior_scale=sp,
                    yearly_seasonality=True, weekly_seasonality=True)
    model.fit(train_df)
    
    future = model.make_future_dataframe(periods=len(test_df))
    forecast = model.predict(future)

    y_true = test_df['y'].values
    y_pred = forecast['yhat'].iloc[-len(test_df):].values
    
    rmse = np.sqrt(mean_squared_error(y_true, y_pred))
    mape = mean_absolute_percentage_error(y_true, y_pred)
    
    # Fitness function: Semakin kecil error, semakin baik (Minimasi)
    return 0.5 * rmse + 0.5 * mape

def slime_mould_algorithm(fitness_func, lb, ub, train_df, test_df, pop_size=5, max_iter=5):
    # Validasi input minimal
    pop_size = max(3, int(pop_size))
    max_iter = max(1, int(max_iter))

    dim = len(lb)
    pop = np.random.uniform(lb, ub, (pop_size, dim))
    fitness = np.array([fitness_func(ind, train_df, test_df) for ind in pop])

    best_idx = np.argmin(fitness)
    best_sol = pop[best_idx]
    best_fit = fitness[best_idx]

    for t in range(max_iter):
        # Sorting populasi berdasarkan fitness terbaik
        idx = np.argsort(fitness)
        pop, fitness = pop[idx], fitness[idx]
        
        # Update posisi mirip Slime Mould
        epsilon = 1e-6
        a = np.arctanh(1 - (t / max_iter) - epsilon)

        for i in range(pop_size):
            if np.random.rand() < 0.5:
                diff = pop[np.random.randint(pop_size)] - pop[np.random.randint(pop_size)]
                pop[i] = best_sol + a * diff
            else:
                pop[i] = lb + np.random.rand(dim) * (ub - lb)

            # Pastikan parameter tetap dalam batas (Boundary Check)
            pop[i] = np.clip(pop[i], lb, ub)
            fitness[i] = fitness_func(pop[i], train_df, test_df)

        if fitness.min() < best_fit:
            best_fit = fitness.min()
            best_sol = pop[np.argmin(fitness)]
            
    return best_sol

def run_model_logic(model_type, data_source, custom_pop=5, custom_iter=5):
    df = pd.DataFrame()

    # A. CEK SUMBER DATA
    if data_source == 'excel':
        if not os.path.exists('adel.xlsx'):
            return {"error": "File adel.xlsx tidak ditemukan!"}
        try:
            df = pd.read_excel('adel.xlsx')
            df = df[['Date', 'First.Time.Visits']].rename(columns={'Date': 'ds', 'First.Time.Visits': 'y'})
        except Exception as e:
            return {"error": f"Gagal baca Excel: {str(e)}"}
    else:
        conn = get_db_connection()
        df = pd.read_sql_query("SELECT date as ds, visits as y FROM visitors ORDER BY date ASC", conn)
        conn.close()
        if df.empty:
            return {"error": "Database kosong. Input data dulu atau gunakan Excel."}

    # B. PREPROCESSING
    df['ds'] = pd.to_datetime(df['ds'])
    df.dropna(inplace=True)
    df = df.sort_values('ds').reset_index(drop=True)

    if len(df) < 10:
        return {"error": "Data terlalu sedikit (Min. 10 baris)."}

    # Split 80:20
    train_size = int(len(df) * 0.8)
    train_df = df.iloc[:train_size]
    test_df = df.iloc[train_size:]

    # C. OPTIMASI / BASELINE
    if model_type == 'sma':
        lb = np.array([0.001, 0.01]) # Batas Bawah [Changepoint, Seasonality]
        ub = np.array([0.5, 10.0])   # Batas Atas
        best_params = slime_mould_algorithm(
            prophet_fitness, lb, ub, train_df, test_df, 
            pop_size=custom_pop, max_iter=custom_iter
        )
        cp, sp = best_params[0], best_params[1]
    else:
        cp, sp = 0.05, 1.0 # Default Prophet

    # D. FORECASTING FINAL
    model = Prophet(changepoint_prior_scale=cp, seasonality_prior_scale=sp, 
                    yearly_seasonality=True, weekly_seasonality=True)
    model.fit(train_df)
    
    future = model.make_future_dataframe(periods=len(test_df) + 30)
    forecast = model.predict(future)
    
    # Evaluasi
    y_true = test_df['y'].values
    y_pred = forecast['yhat'].iloc[train_size:len(df)].values
    
    rmse = np.sqrt(mean_squared_error(y_true, y_pred))
    mape = mean_absolute_percentage_error(y_true, y_pred)

    result = {
        "source": "Excel" if data_source == 'excel' else "Database",
        "params": f"Pop:{custom_pop}, Iter:{custom_iter}" if model_type == 'sma' else "Default",
        "metrics": {
            "rmse": f"{rmse:.4f}", "mape": f"{mape:.4f}",
            "raw_rmse": float(rmse), "raw_mape": float(mape)
        },
        "main_chart": {
            "labels": forecast['ds'].dt.strftime('%Y-%m-%d').tolist()[-100:],
            "actual": ([None] * (100 - len(test_df) - 30)) + test_df['y'].tolist() + ([None] * 30),
            "yhat": forecast['yhat'].tolist()[-100:]
        },
        "components": {
            "trend": forecast['trend'].tail(50).tolist(),
            "trend_labels": forecast['ds'].dt.strftime('%Y-%m-%d').tail(50).tolist(),
            "weekly": model.predict(pd.DataFrame({'ds': pd.date_range(start='2023-01-01', periods=7)}))['weekly'].tolist(),
            "yearly": model.predict(pd.DataFrame({'ds': pd.date_range(start='2023-01-01', periods=12, freq='MS')}))['yearly'].tolist()
        }
    }
    return result

# --- 3. ROUTES ---
@app.route('/')
def index():
    return render_template('index.html')

# API: Menjalankan Model
@app.route('/run/<model_type>')
def run_test(model_type):
    source = request.args.get('source', 'db')
    try:
        pop = int(request.args.get('pop', 5))
        iter_ = int(request.args.get('iter', 5))
    except: pop, iter_ = 5, 5

    try:
        res = run_model_logic(model_type, source, pop, iter_)
        if "error" in res: return jsonify(res), 500

        # Simpan History
        conn = get_db_connection()
        try:
            conn.execute('INSERT INTO history (date, model, source, rmse, mape, full_data) VALUES (?,?,?,?,?,?)',
                         (datetime.now().strftime("%Y-%m-%d %H:%M"), model_type.upper(), 
                          res['source'], res['metrics']['raw_rmse'], res['metrics']['raw_mape'], json.dumps(res)))
        except sqlite3.OperationalError:
            conn.execute('ALTER TABLE history ADD COLUMN source TEXT') # Auto-fix old db
            conn.execute('INSERT INTO history (date, model, source, rmse, mape, full_data) VALUES (?,?,?,?,?,?)',
                         (datetime.now().strftime("%Y-%m-%d %H:%M"), model_type.upper(), 
                          res['source'], res['metrics']['raw_rmse'], res['metrics']['raw_mape'], json.dumps(res)))
        conn.commit()
        conn.close()
        return jsonify(res)
    except Exception as e:
        print(e)
        return jsonify({"error": str(e)}), 500

# API: CRUD Pengunjung
@app.route('/api/visitors', methods=['GET', 'POST'])
def visitors_api():
    conn = get_db_connection()
    if request.method == 'GET':
        data = conn.execute('SELECT * FROM visitors ORDER BY date DESC').fetchall()
        conn.close()
        return jsonify([dict(row) for row in data])
    elif request.method == 'POST':
        try:
            d = request.json
            conn.execute('INSERT INTO visitors (date, visits) VALUES (?, ?)', (d['date'], d['visits']))
            conn.commit()
            conn.close()
            return jsonify({"success": True})
        except Exception as e:
            return jsonify({"error": str(e)}), 500

@app.route('/api/visitors/<int:id>', methods=['PUT', 'DELETE'])
def visitor_item_api(id):
    conn = get_db_connection()
    if request.method == 'DELETE':
        conn.execute('DELETE FROM visitors WHERE id = ?', (id,))
    elif request.method == 'PUT':
        d = request.json
        conn.execute('UPDATE visitors SET date = ?, visits = ? WHERE id = ?', (d['date'], d['visits'], id))
    conn.commit()
    conn.close()
    return jsonify({"success": True})

# API: History
@app.route('/api/history', methods=['GET'])
def history_list_api():
    conn = get_db_connection()
    try:
        data = conn.execute('SELECT id, date, model, source, rmse, mape FROM history ORDER BY id DESC').fetchall()
    except: data = []
    conn.close()
    return jsonify([dict(row) for row in data])

@app.route('/api/history/<int:id>', methods=['GET', 'DELETE'])
def history_item_api(id):
    conn = get_db_connection()
    if request.method == 'DELETE':
        conn.execute('DELETE FROM history WHERE id = ?', (id,))
        conn.commit()
        conn.close()
        return jsonify({"success": True})
    else:
        row = conn.execute('SELECT full_data FROM history WHERE id=?', (id,)).fetchone()
        conn.close()
        return row[0] if row else jsonify({"error": "Not found"}), 404

if __name__ == '__main__':
    app.run(debug=True)