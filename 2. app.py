import os
import subprocess
import uuid
from flask import Flask, render_template, request, send_from_directory, jsonify
import static_ffmpeg

static_ffmpeg.add_paths()

app = Flask(__name__)

UPLOAD_FOLDER = 'uploads'
OUTPUT_FOLDER = 'outputs'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(OUTPUT_FOLDER, exist_ok=True)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/edit', methods=['POST'])
def edit_video():
    if 'video' not in request.files:
        return jsonify({'error': 'कोई वीडियो नहीं मिला'}), 400
    
    video = request.files['video']
    if video.filename == '':
        return jsonify({'error': 'कृपया एक वीडियो चुनें'}), 400

    start_time = request.form.get('start_time', '0')
    duration = request.form.get('duration', '10')
    speed = request.form.get('speed', '1.0')
    filter_type = request.form.get('filter', 'none')

    unique_id = str(uuid.uuid4())[:8]
    input_path = os.path.join(UPLOAD_FOLDER, f"in_{unique_id}.mp4")
    output_filename = f"capcut_3d_{unique_id}.mp4"
    output_path = os.path.join(OUTPUT_FOLDER, output_filename)

    video.save(input_path)

    vf_list = []
    if speed == '0.5':
        vf_list.append("setpts=2.0*PTS")
    elif speed == '2.0':
        vf_list.append("setpts=0.5*PTS")

    if filter_type == 'bw':
        vf_list.append("hue=s=0")
    elif filter_type == 'cinema':
        vf_list.append("eq=contrast=1.2:saturation=1.3")

    vf_list.append("scale=-2:720")
    vf_string = ",".join(vf_list)

    command = [
        'ffmpeg', '-y',
        '-ss', str(start_time),
        '-t', str(duration),
        '-i', input_path,
        '-vf', vf_string,
        '-c:v', 'libx264', '-preset', 'ultrafast',
        '-c:a', 'aac',
        output_path
    ]

    try:
        subprocess.run(command, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        if os.path.exists(input_path):
            os.remove(input_path)
        return jsonify({
            'status': 'success',
            'download_url': f"/download/{output_filename}",
            'filename': output_filename
        })
    except Exception as e:
        return jsonify({'error': 'वीडियो एडिट करने में समस्या आई।'}), 500

@app.route('/download/<filename>')
def download_file(filename):
    return send_from_directory(OUTPUT_FOLDER, filename, as_attachment=True)

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port)
    
