import sqlite3
import os
import io
import json
import zipfile
import shutil
import tempfile
from datetime import datetime
from flask import Flask, render_template, g, request, redirect, url_for, send_from_directory, send_file

app = Flask(__name__)
app.config['DATABASE'] = 'database.db'
app.config['UPLOAD_FOLDER'] = 'recordings'

# --- Database Setup ---
def get_db():
    if 'db' not in g:
        g.db = sqlite3.connect(
            app.config['DATABASE'],
            detect_types=sqlite3.PARSE_DECLTYPES
        )
        g.db.row_factory = sqlite3.Row
    return g.db

@app.teardown_appcontext
def close_db(e=None):
    db = g.pop('db', None)
    if db is not None:
        db.close()

def init_db():
    db = get_db()
    with app.open_resource('schema.sql') as f:
        db.executescript(f.read().decode('utf8'))

@app.cli.command('init-db')
def init_db_command():
    """Clears existing data and creates new tables."""
    init_db()
    print('Initialized the database.')

# --- Backend Logic ---

@app.route('/')
def index():
    db = get_db()
    messages = db.execute(
        'SELECT id, content, timestamp FROM messages ORDER BY timestamp DESC'
    ).fetchall()
    voice_memos = db.execute(
        'SELECT id, filename, timestamp FROM voice_memos ORDER BY timestamp DESC'
    ).fetchall()
    return render_template('index.html', messages=messages, voice_memos=voice_memos)

@app.route('/add_message', methods=['POST'])
def add_message():
    content = request.form['content']
    if content:
        db = get_db()
        db.execute(
            'INSERT INTO messages (content) VALUES (?)', (content,)
        )
        db.commit()
    return redirect(url_for('index'))

@app.route('/add_memo', methods=['POST'])
def add_memo():
    if 'audio' not in request.files:
        return redirect(request.url)
    audio_file = request.files['audio']
    if audio_file.filename == '':
        return redirect(request.url)
    if audio_file:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"recording_{timestamp}.wav"
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        audio_file.save(filepath)
        db = get_db()
        db.execute(
            'INSERT INTO voice_memos (filename) VALUES (?)', (filename,)
        )
        db.commit()
    return redirect(url_for('index'))

@app.route('/play/<path:filename>')
def play(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

# --- Import/Export ---
@app.route('/export')
def export_data():
    db = get_db()
    messages = db.execute('SELECT content, timestamp FROM messages').fetchall()
    voice_memos = db.execute('SELECT filename, timestamp FROM voice_memos').fetchall()

    data_to_export = {
        'messages': [
            {'content': row['content'], 'timestamp': row['timestamp'].isoformat()} for row in messages
        ],
        'voice_memos': [
            {'filename': row['filename'], 'timestamp': row['timestamp'].isoformat()} for row in voice_memos
        ]
    }

    memory_file = io.BytesIO()
    with zipfile.ZipFile(memory_file, 'w', zipfile.ZIP_DEFLATED) as zf:
        zf.writestr('data.json', json.dumps(data_to_export, indent=4))
        for memo in voice_memos:
            filename = memo['filename']
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            if os.path.exists(filepath):
                zf.write(filepath, arcname=os.path.join('recordings', filename))

    memory_file.seek(0)
    return send_file(
        memory_file,
        mimetype='application/zip',
        as_attachment=True,
        download_name='communicator_export.zip'
    )

@app.route('/import', methods=['POST'])
def import_data():
    if 'import_file' not in request.files:
        return redirect(url_for('index'))

    file = request.files['import_file']

    if file.filename == '' or not file.filename.endswith('.zip'):
        return redirect(url_for('index'))

    with tempfile.TemporaryDirectory() as temp_dir:
        zip_path = os.path.join(temp_dir, file.filename)
        file.save(zip_path)

        with zipfile.ZipFile(zip_path, 'r') as zf:
            zf.extractall(temp_dir)

        json_path = os.path.join(temp_dir, 'data.json')
        if os.path.exists(json_path):
            with open(json_path, 'r') as f:
                imported_data = json.load(f)

            db = get_db()

            # Import messages
            if 'messages' in imported_data:
                for msg in imported_data['messages']:
                    exists = db.execute(
                        'SELECT id FROM messages WHERE content = ? AND timestamp = ?',
                        (msg['content'], datetime.fromisoformat(msg['timestamp']))
                    ).fetchone()
                    if not exists:
                        db.execute(
                            'INSERT INTO messages (content, timestamp) VALUES (?, ?)',
                            (msg['content'], datetime.fromisoformat(msg['timestamp']))
                        )

            # Import voice memos
            if 'voice_memos' in imported_data:
                for memo in imported_data['voice_memos']:
                    exists = db.execute(
                        'SELECT id FROM voice_memos WHERE filename = ?', (memo['filename'],)
                    ).fetchone()
                    if not exists:
                        imported_audio_path = os.path.join(temp_dir, 'recordings', memo['filename'])
                        target_audio_path = os.path.join(app.config['UPLOAD_FOLDER'], memo['filename'])
                        if os.path.exists(imported_audio_path):
                            shutil.copy2(imported_audio_path, target_audio_path)
                            db.execute(
                                'INSERT INTO voice_memos (filename, timestamp) VALUES (?, ?)',
                                (memo['filename'], datetime.fromisoformat(memo['timestamp']))
                            )
            db.commit()

    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True)
