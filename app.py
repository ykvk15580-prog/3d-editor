import os
import subprocess
import uuid
import traceback
from flask import Flask, render_template, request, send_from_directory, redirect
import static_ffmpeg

static_ffmpeg.add_paths()

app = Flask(__name__, template_folder='templates')

UPLOAD_FOLDER = 'uploads'
OUTPUT_FOLDER = 'outputs'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(OUTPUT_FOLDER, exist_ok=True)

@app.route('/')
def index():
    try:
        if os.path.exists(os.path.join('templates', 'index.html')):
            return render_template('index.html')
        elif os.path.exists('index.html'):
            with open('index.html', 'r', encoding='utf-8') as f:
                return f.read()
        else:
            return "<h2 style='color:white;background:black;padding:20px;'>⚠️ GitHub पर templates/index.html फाइल नहीं मिली!</h2>"
    except Exception as e:
        return f"<pre style='color:red;background:black;padding:20px;'>Error: {str(e)}\n{traceback.format_exc()}</pre>"

@app.route('/edit', methods=['GET', 'POST'])
def edit_video():
    if request.method == 'GET':
        return redirect('/')
    try:
        has_video = 'video' in request.files and request.files['video'].filename != ''
        has_photo = 'photo_input' in request.files and request.files['photo_input'].filename != ''

        if not has_video and not has_photo:
            return "<h2 style='color:white;background:black;padding:20px;'>❌ कृपया पहले कोई वीडियो या फोटो चुनें! <a href='/' style='color:cyan;'>वापस जाएं</a></h2>", 400

        export_mode = request.form.get('export_mode', 'video')
        gaming_preset = request.form.get('gaming_preset', 'none')
        cinema_preset = request.form.get('cinema_preset', 'none')
        start_time = request.form.get('start_time', '0')
        duration = request.form.get('duration', '10')
        speed = request.form.get('speed', '1.0')
        fps_val = request.form.get('fps_val', 'original')
        ratio = request.form.get('ratio', 'original')
        crop_mode = request.form.get('crop_mode', 'none')
        motion_fx = request.form.get('motion_fx', 'none')
        vfx = request.form.get('vfx', 'none')
        visualizer = request.form.get('visualizer', 'no')
        frame_style = request.form.get('frame_style', 'none')
        chroma_key = request.form.get('chroma_key', 'no')
        transition = request.form.get('transition', 'none')
        filter_type = request.form.get('filter', 'none')
        brightness = request.form.get('brightness', '0')
        contrast = request.form.get('contrast', '1.0')
        saturation = request.form.get('saturation', '1.0')
        gamma_val = request.form.get('gamma_val', '1.0')
        transform = request.form.get('transform', 'none')
        reverse_vid = request.form.get('reverse_vid', 'no')
        overlay_text = request.form.get('overlay_text', '').strip()
        text_style = request.form.get('text_style', 'static')
        text_color = request.form.get('text_color', 'white')
        text_pos = request.form.get('text_pos', 'bottom')
        mute_video = request.form.get('mute_video', 'no')
        voice_fx = request.form.get('voice_fx', 'normal')
        audio_eq = request.form.get('audio_eq', 'none')
        quality = request.form.get('quality', '720')
        compress_crf = request.form.get('compress_crf', '23')

        unique_id = str(uuid.uuid4())[:8]
        input_path = os.path.join(UPLOAD_FOLDER, f"in1_{unique_id}.mp4")
        audio_path = None
        logo_path = None
        video2_path = None

        if 'bg_music' in request.files and request.files['bg_music'].filename != '':
            audio_file = request.files['bg_music']
            audio_path = os.path.join(UPLOAD_FOLDER, f"aud_{unique_id}.mp3")
            audio_file.save(audio_path)

        if 'logo_img' in request.files and request.files['logo_img'].filename != '':
            logo_file = request.files['logo_img']
            logo_path = os.path.join(UPLOAD_FOLDER, f"logo_{unique_id}.png")
            logo_file.save(logo_path)

        if has_photo and not has_video:
            photo_file = request.files['photo_input']
            photo_path = os.path.join(UPLOAD_FOLDER, f"pic_{unique_id}.jpg")
            photo_file.save(photo_path)
            photo_zoom = request.form.get('photo_zoom', 'zoom_in')
            
            zp_filter = "scale=1280:720:force_original_aspect_ratio=decrease,pad=1280:720:(ow-iw)/2:(oh-ih)/2:black"
            if photo_zoom == 'zoom_in':
                zp_filter = "scale=1280:720,zoompan=z='min(zoom+0.0015,1.3)':d=250:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s=1280x720"
            elif photo_zoom == 'reels_zoom':
                zp_filter = "scale=720:1280,zoompan=z='min(zoom+0.0015,1.3)':d=250:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s=720x1280"

            pic_cmd = ['ffmpeg', '-y', '-loop', '1', '-i', photo_path]
            if audio_path:
                pic_cmd.extend(['-i', audio_path, '-c:a', 'aac', '-shortest'])
            pic_cmd.extend(['-t', str(duration), '-vf', zp_filter, '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-preset', 'ultrafast', input_path])
            
            subprocess.run(pic_cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            if os.path.exists(photo_path): os.remove(photo_path)
        else:
            request.files['video'].save(input_path)

        if export_mode == 'mp3':
            mp3_filename = f"GodMode_Audio_{unique_id}.mp3"
            mp3_path = os.path.join(OUTPUT_FOLDER, mp3_filename)
            mp3_cmd = ['ffmpeg', '-y', '-ss', str(start_time), '-t', str(duration), '-i', input_path, '-q:a', '0', '-map', 'a', mp3_path]
            subprocess.run(mp3_cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            if os.path.exists(input_path): os.remove(input_path)
            return redirect(f"/download/{mp3_filename}")

        if export_mode == 'photo':
            img_filename = f"GodMode_4K_Frame_{unique_id}.jpg"
            img_path = os.path.join(OUTPUT_FOLDER, img_filename)
            img_cmd = ['ffmpeg', '-y', '-ss', str(start_time), '-i', input_path, '-vframes', '1', '-q:v', '2', img_path]
            subprocess.run(img_cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            if os.path.exists(input_path): os.remove(input_path)
            return redirect(f"/download/{img_filename}")

        if export_mode == 'gif':
            gif_filename = f"GodMode_Sticker_{unique_id}.gif"
            gif_path = os.path.join(OUTPUT_FOLDER, gif_filename)
            gif_cmd = ['ffmpeg', '-y', '-ss', str(start_time), '-t', '5', '-i', input_path, '-vf', 'fps=12,scale=360:-1:flags=lanczos', gif_path]
            subprocess.run(gif_cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            if os.path.exists(input_path): os.remove(input_path)
            return redirect(f"/download/{gif_filename}")

        output_filename = f"GodMode_Ultimate_{unique_id}.mp4"
        output_path = os.path.join(OUTPUT_FOLDER, output_filename)

        if 'video2' in request.files and request.files['video2'].filename != '':
            v2_file = request.files['video2']
            video2_path = os.path.join(UPLOAD_FOLDER, f"in2_{unique_id}.mp4")
            v2_file.save(video2_path)

        if gaming_preset == 'headshot_slowmo':
            speed = '0.5'
            filter_type = 'vivid'
            vfx = 'rgb_shift'
            audio_eq = 'bass'
        elif gaming_preset == 'cyber_montage':
            filter_type = 'cyberpunk'
            vfx = 'edge_glow'
            frame_style = 'neon_cyan'
            fps_val = '60'
        elif gaming_preset == 'sniper_zoom':
            crop_mode = 'zoom_30'
            motion_fx = 'camera_shake'
            filter_type = 'sharpen'
        elif gaming_preset == 'shorts_gaming':
            ratio = '9:16_blur'
            filter_type = 'vivid'
            fps_val = '60'
        elif gaming_preset == 'pro_streamer':
            frame_style = 'neon_pink'
            filter_type = 'vivid'
            visualizer = 'yes'

        if cinema_preset == 'ramayana_epic':
            frame_style = 'cinema_bars'
            filter_type = 'divine_gold'
            vfx = 'sun_bloom'
            speed = '0.75'
        elif cinema_preset == 'mahabharata_war':
            frame_style = 'cinema_bars'
            filter_type = 'teal_orange'
            motion_fx = 'camera_shake'
            vfx = 'vignette'
        elif cinema_preset == 'neelkanth_divine':
            filter_type = 'divine_blue'
            vfx = 'sun_bloom'
            frame_style = 'gold_border'
        elif cinema_preset == 'hollywood_imax':
            frame_style = 'cinema_bars'
            filter_type = 'teal_orange'
            fps_val = '24'

        vf_list = []

        if chroma_key == 'yes':
            vf_list.append("chromakey=0x00FF00:0.25:0.1")

        if crop_mode == 'square_center':
            vf_list.append("crop=min(iw\\,ih):min(iw\\,ih)")
        elif crop_mode == 'zoom_15':
            vf_list.append("crop=iw*0.85:ih*0.85")
        elif crop_mode == 'zoom_30':
            vf_list.append("crop=iw*0.70:ih*0.70")

        if reverse_vid == 'yes':
            vf_list.append("reverse")

        if speed == '0.5':
            vf_list.append("setpts=2.0*PTS")
        elif speed == '0.75':
            vf_list.append("setpts=1.33*PTS")
        elif speed == '1.5':
            vf_list.append("setpts=0.66*PTS")
        elif speed == '2.0':
            vf_list.append("setpts=0.5*PTS")

        if motion_fx == 'smooth_zoom':
            vf_list.append("zoompan=z='min(zoom+0.0015,1.25)':d=1:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s=720x1280")
        elif motion_fx == 'camera_shake':
            vf_list.append("crop=iw*0.9:ih*0.9:x='(iw-ow)/2+16*sin(n*0.9)':y='(ih-oh)/2+16*cos(n*0.9)'")

        if transform == 'hflip':
            vf_list.append("hflip")
        elif transform == 'vflip':
            vf_list.append("vflip")
        elif transform == 'rotate90':
            vf_list.append("transpose=1")
        elif transform == 'rotate270':
            vf_list.append("transpose=2")

        if vfx == 'sun_bloom':
            vf_list.append("split[a][b];[b]gblur=sigma=12,eq=brightness=0.15:saturation=1.4[glow];[a][glow]blend=all_mode=screen:all_opacity=0.45")
        elif vfx == 'vignette':
            vf_list.append("vignette=PI/4")
        elif vfx == 'edge_glow':
            vf_list.append("edgedetect=low=0.1:high=0.4")
        elif vfx == 'noise':
            vf_list.append("noise=alls=25:allf=t+u")
        elif vfx == 'mirror_split':
            vf_list.append("crop=iw/2:ih:0:0,split[left][tmp];[tmp]hflip[right];[left][right]hstack")
        elif vfx == 'kaleidoscope':
            vf_list.append("crop=iw/2:ih/2:0:0,split[tl][tr];[tr]hflip[trf];[tl][trf]hstack[top];[top]split[t1][b1];[b1]vflip[b1f];[t1][b1f]vstack")
        elif vfx == 'negative':
            vf_list.append("negate")
        elif vfx == 'soft_blur':
            vf_list.append("gblur=sigma=3")
        elif vfx == 'sketch':
            vf_list.append("edgedetect=mode=colormix:high=0")
        elif vfx == 'cartoon':
            vf_list.append("bilateral=sigmaS=5:sigmaR=0.1,unsharp=5:5:1.5")
        elif vfx == 'rgb_shift':
            vf_list.append("rgbashift=rh=-6:bh=6")
        elif vfx == 'pixelate':
            vf_list.append("scale=iw/12:ih/12,scale=iw*12:ih*12:flags=neighbor")
        elif vfx == 'emboss':
            vf_list.append("convolution='0 -1 0 -1 4 -1 0 -1 0:1:1:1:1:128:128:128:0'")

        vf_list.append(f"eq=brightness={brightness}:contrast={contrast}:saturation={saturation}:gamma={gamma_val}")

        if filter_type == 'divine_gold':
            vf_list.append("colorbalance=rs=0.25:gs=0.12:bs=-0.22,eq=contrast=1.2:saturation=1.35")
        elif filter_type == 'divine_blue':
            vf_list.append("colorbalance=rs=-0.2:gs=0.05:bs=0.28,eq=contrast=1.22:saturation=1.3")
        elif filter_type == 'bw':
            vf_list.append("hue=s=0")
        elif filter_type == 'cinema':
            vf_list.append("curves=vintage")
        elif filter_type == 'teal_orange':
            vf_list.append("colorbalance=rs=0.2:gs=-0.05:bs=-0.2:rm=-0.1:gm=0.05:bm=0.15")
        elif filter_type == 'vivid':
            vf_list.append("eq=contrast=1.28:saturation=1.5")
        elif filter_type == 'sharpen':
            vf_list.append("unsharp=5:5:1.5:5:5:0.0")
        elif filter_type == 'cyberpunk':
            vf_list.append("colorbalance=rs=0.25:gs=-0.15:bs=0.25,eq=contrast=1.3:saturation=1.4")

        if frame_style == 'cinema_bars':
            vf_list.append("drawbox=y=0:color=black:width=iw:height=ih*0.13:t=fill,drawbox=y=ih*0.87:color=black:width=iw:height=ih*0.13:t=fill")
        elif frame_style == 'neon_cyan':
            vf_list.append("drawbox=x=0:y=0:w=iw:h=ih:color=0x00F0FF:t=12")
        elif frame_style == 'neon_pink':
            vf_list.append("drawbox=x=0:y=0:w=iw:h=ih:color=0xFF007F:t=12")
        elif frame_style == 'gold_border':
            vf_list.append("drawbox=x=0:y=0:w=iw:h=ih:color=0xFFD700:t=16")

        if transition == 'fade_in':
            vf_list.append("fade=t=in:st=0:d=1.2")
        elif transition == 'fade_both':
            end_fade = max(0, float(duration) - 1.2)
            vf_list.append(f"fade=t=in:st=0:d=1.0,fade=t=out:st={end_fade}:d=1.0")

        if overlay_text:
            safe_text = overlay_text.replace("'", "").replace(":", " ")
            y_coord = "h-th-45"
            if text_pos == 'top':
                y_coord = "45"
            elif text_pos == 'center':
                y_coord = "(h-text_h)/2"
            
            if text_style == 'scroll':
                vf_list.append(f"drawtext=text='{safe_text}':fontcolor={text_color}:fontsize=36:box=1:boxcolor=black@0.75:boxborderw=10:x=w-mod(t*160\\,w+tw):y={y_coord}")
            else:
                vf_list.append(f"drawtext=text='{safe_text}':fontcolor={text_color}:fontsize=38:box=1:boxcolor=black@0.7:boxborderw=10:x=(w-text_w)/2:y={y_coord}")

        if fps_val != 'original':
            vf_list.append(f"fps={fps_val}")

        if ratio == '9:16_blur':
            vf_list.append("split[original][copy];[copy]scale=720:1280:force_original_aspect_ratio=increase,crop=720:1280,boxblur=20:5[blurred];[original]scale=720:-2[scaled];[blurred][scaled]overlay=(W-w)/2:(H-h)/2")
        elif ratio == '9:16':
            vf_list.append("scale=720:1280:force_original_aspect_ratio=decrease,pad=720:1280:(ow-iw)/2:(oh-ih)/2:black")
        elif ratio == '16:9':
            vf_list.append("scale=1280:720:force_original_aspect_ratio=decrease,pad=1280:720:(ow-iw)/2:(oh-ih)/2:black")
        elif ratio == '1:1':
            vf_list.append("scale=720:720:force_original_aspect_ratio=decrease,pad=720:720:(ow-iw)/2:(oh-ih)/2:black")
        else:
            vf_list.append(f"scale=-2:{quality}")

        vf_string = ",".join(vf_list)

        if video2_path:
            merge_cmd = [
                'ffmpeg', '-y', '-ss', str(start_time), '-t', str(duration), '-i', input_path, '-i', video2_path,
                '-filter_complex', f"[0:v]scale=1280:720:force_original_aspect_ratio=decrease,pad=1280:720:(ow-iw)/2:(oh-ih)/2:black,setsar=1[v0];[1:v]scale=1280:720:force_original_aspect_ratio=decrease,pad=1280:720:(ow-iw)/2:(oh-ih)/2:black,setsar=1[v1];[v0][v1]concat=n=2:v=1:a=0[outv]",
                '-map', '[outv]', '-c:v', 'libx264', '-preset', 'ultrafast', output_path
            ]
            subprocess.run(merge_cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            if os.path.exists(input_path): os.remove(input_path)
            if os.path.exists(video2_path): os.remove(video2_path)
            return redirect(f"/download/{output_filename}")

        command = ['ffmpeg', '-y', '-ss', str(start_time), '-t', str(duration), '-i', input_path]

        if logo_path:
            command.extend(['-i', logo_path])
            filter_complex = f"[0:v]{vf_string}[base];[1:v]scale=110:-1[wm];[base][wm]overlay=W-w-20:20"
            command.extend(['-filter_complex', filter_complex])
        elif visualizer == 'yes' and not audio_path and mute_video != 'yes':
            vis_fc = f"[0:v]{vf_string}[base];[0:a]showwaves=s=480x90:mode=line:colors=0x00F0FF@0.85[waves];[base][waves]overlay=(W-w)/2:H-h-15"
            command.extend(['-filter_complex', vis_fc])
        else:
            command.extend(['-vf', vf_string])

        if audio_path:
            audio_idx = '2:a:0' if logo_path else '1:a:0'
            command.extend(['-i', audio_path, '-map', '0:v:0' if not logo_path else '[base]', '-map', audio_idx, '-shortest'])
        elif mute_video == 'yes':
            command.extend(['-an'])

        af_list = []
        if not audio_path and mute_video != 'yes':
            if reverse_vid == 'yes':
                af_list.append("areverse")
            if voice_fx == 'akashvani':
                af_list.append("asetrate=44100*0.85,aresample=44100,aecho=0.8:0.9:120:0.5")
            elif voice_fx == 'chipmunk':
                af_list.append("asetrate=44100*1.35,aresample=44100")
            elif voice_fx == 'deep':
                af_list.append("asetrate=44100*0.72,aresample=44100")
            elif voice_fx == 'echo':
                af_list.append("aecho=0.8:0.88:60:0.4")
            elif voice_fx == 'robot':
                af_list.append("afftfilt=real='hypot(re,im)*sin(0)':imag='hypot(re,im)*cos(0)':win_size=512:overlap=0.75")
            
            if audio_eq == 'bass':
                af_list.append("bass=g=14:f=100:w=0.6")
            elif audio_eq == 'loud':
                af_list.append("volume=2.2")
            elif audio_eq == '8d':
                af_list.append("apulsator=hz=0.125")

        if af_list:
            command.extend(['-af', ",".join(af_list), '-c:a', 'aac'])
        elif not audio_path and mute_video != 'yes':
            command.extend(['-c:a', 'aac'])

        command.extend([
            '-c:v', 'libx264', '-crf', str(compress_crf), '-preset', 'ultrafast',
            output_path
        ])

        subprocess.run(command, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        if os.path.exists(input_path): os.remove(input_path)
        if audio_path and os.path.exists(audio_path): os.remove(audio_path)
        if logo_path and os.path.exists(logo_path): os.remove(logo_path)
        return redirect(f"/download/{output_filename}")
    except Exception as e:
        return f"<div style='color:white;background:#111;padding:20px;font-family:sans-serif;'><h3>❌ वीडियो प्रोसेसिंग में समस्या आई:</h3><p style='color:#ff5252;'>{str(e)}</p><a href='/' style='color:#00f0ff;'>⬅ वापस स्टूडियो में जाएं</a></div>", 500

@app.route('/download/<filename>')
def download_file(filename):
    return send_from_directory(OUTPUT_FOLDER, filename, as_attachment=True)

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port)
    
