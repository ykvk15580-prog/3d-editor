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

    # सभी CapCut All-in-One सेटिंग्स प्राप्त करें
    start_time = request.form.get('start_time', '0')
    duration = request.form.get('duration', '10')
    speed = request.form.get('speed', '1.0')
    ratio = request.form.get('ratio', 'original')
    filter_type = request.form.get('filter', 'none')
    brightness = request.form.get('brightness', '0')
    contrast = request.form.get('contrast', '1.0')
    saturation = request.form.get('saturation', '1.0')
    transform = request.form.get('transform', 'none')
    reverse_vid = request.form.get('reverse_vid', 'no')
    overlay_text = request.form.get('overlay_text', '').strip()
    text_color = request.form.get('text_color', 'white')
    text_pos = request.form.get('text_pos', 'bottom')
    mute_video = request.form.get('mute_video', 'no')
    quality = request.form.get('quality', '720')

    unique_id = str(uuid.uuid4())[:8]
    input_path = os.path.join(UPLOAD_FOLDER, f"in_{unique_id}.mp4")
    output_filename = f"CapCut_Studio_{unique_id}.mp4"
    output_path = os.path.join(OUTPUT_FOLDER, output_filename)
    audio_path = None

    video.save(input_path)

    if 'bg_music' in request.files and request.files['bg_music'].filename != '':
        audio_file = request.files['bg_music']
        audio_path = os.path.join(UPLOAD_FOLDER, f"aud_{unique_id}.mp3")
        audio_file.save(audio_path)

    vf_list = []

    # 1. रिवर्स वीडियो (Reverse)
    if reverse_vid == 'yes':
        vf_list.append("reverse")

    # 2. स्पीड कंट्रोल
    if speed == '0.5':
        vf_list.append("setpts=2.0*PTS")
    elif speed == '0.75':
        vf_list.append("setpts=1.33*PTS")
    elif speed == '1.5':
        vf_list.append("setpts=0.66*PTS")
    elif speed == '2.0':
        vf_list.append("setpts=0.5*PTS")

    # 3. रोटेट / फ्लिप / ज़ूम
    if transform == 'hflip':
        vf_list.append("hflip")
    elif transform == 'vflip':
        vf_list.append("vflip")
    elif transform == 'rotate90':
        vf_list.append("transpose=1")
    elif transform == 'zoom':
        vf_list.append("crop=iw*0.8:ih*0.8")

    # 4. आस्पेक्ट रेशियो (Reels 9:16, YouTube 16:9, Square 1:1)
    if ratio == '9:16':
        vf_list.append("scale=720:1280:force_original_aspect_ratio=decrease,pad=720:1280:(ow-iw)/2:(oh-ih)/2:black")
    elif ratio == '16:9':
        vf_list.append("scale=1280:720:force_original_aspect_ratio=decrease,pad=1280:720:(ow-iw)/2:(oh-ih)/2:black")
    elif ratio == '1:1':
        vf_list.append("scale=720:720:force_original_aspect_ratio=decrease,pad=720:720:(ow-iw)/2:(oh-ih)/2:black")
    else:
        vf_list.append(f"scale=-2:{quality}")

    # 5. प्रो कलर ग्रेडिंग और कस्टम एडजस्टमेंट
    vf_list.append(f"eq=brightness={brightness}:contrast={contrast}:saturation={saturation}")

    if filter_type == 'bw':
        vf_list.append("hue=s=0")
    elif filter_type == 'cinema':
        vf_list.append("curves=vintage")
    elif filter_type == 'vivid':
        vf_list.append("eq=contrast=1.25:saturation=1.45")
    elif filter_type == 'sharpen':
        vf_list.append("unsharp=5:5:1.2:5:5:0.0")

    # 6. टेक्स्ट ओवरले (पोजिशन और कलर के साथ)
    if overlay_text:
        safe_text = overlay_text.replace("'", "").replace(":", " ")
        y_coord = "h-th-45"
        if text_pos == 'top':
            y_coord = "45"
        elif text_pos == 'center':
            y_coord = "(h-text_h)/2"
        vf_list.append(f"drawtext=text='{safe_text}':fontcolor={text_color}:fontsize=36:box=1:boxcolor=black@0.65:boxborderw=10:x=(w-text_w)/2:y={y_coord}")

    vf_string = ",".join(vf_list)

    command = ['ffmpeg', '-y', '-ss', str(start_time), '-t', str(duration), '-i', input_path]

    if audio_path:
        command.extend(['-i', audio_path, '-map', '0:v:0', '-map', '1:a:0', '-shortest'])
    elif mute_video == 'yes':
        command.extend(['-an'])

    command.extend([
        '-vf', vf_string,
        '-c:v', 'libx264', '-preset', 'ultrafast',
        output_path
    ])

    if not audio_path and mute_video != 'yes':
        if reverse_vid == 'yes':
            command.extend(['-af', 'areverse', '-c:a', 'aac'])
        else:
            command.extend(['-c:a', 'aac'])

    try:
        subprocess.run(command, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        if os.path.exists(input_path):
            os.remove(input_path)
        if audio_path and os.path.exists(audio_path):
            os.remove(audio_path)
        return jsonify({
            'status': 'success',
            'download_url': f"/download/{output_filename}",
            'filename': output_filename
        })
    except Exception as e:
        return jsonify({'error': 'वीडियो एडिट करने में समस्या आई। कृपया छोटा वीडियो (15MB तक) आज़माएं।'}), 500

@app.route('/download/<filename>')
def download_file(filename):
    return send_from_directory(OUTPUT_FOLDER, filename, as_attachment=True)

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port)
    
