#!/usr/bin/env python3
"""
Robust Direct Adam Voice Synthesizer & SFX Master for TikTok Affiliate Videos
"""
import os
import sys
import subprocess
import soundfile as sf
import re

# Add VideoFactory runtime to sys.path
VF_PATH = "/Volumes/Agency/VideoFactory"
VF_PY = os.path.join(VF_PATH, ".runtime", "venv", "lib", "python3.12", "site-packages")
if VF_PY not in sys.path:
    sys.path.insert(0, VF_PY)

from vieneu import Vieneu

tts = Vieneu()
sample_rate = tts.sample_rate

PROJECTS_DIR = "/Volumes/Agency/Products/videofactory_projects/aiev_okcmeng_cleaning_trio"
SFX_DIR = "/Volumes/Agency/VideoFactory/assets/sound-effects"

SCRIPTS_DATA = {
    "video_1_shock_foam_action": "[hook] [sfx:whoosh] Đừ~ng vội đập bỏ bồn cầu hay tốn tiền triệu thuê thợ chỉ vì vết ố đen cứng đầu này nha bà con! [excited] [sfx:fizz] Nhì~n này! Chỉ cần xịt một lớp bọt tuyết OKCMENG đậm đặc, bọt sủi thông minh sẽ tự động bóc tách cặn vôi chỉ sau ba mươi giây mà không cần tốn sức chà xát! [sfx:sparkle] Xối nhẹ nước là trôi sạ~ch bong kin kít, sáng bóng như bồn cầu khách sạn năm sao luôn! Không chỉ bồn cầu, vách kính tắm đọng cặn canxi hay gạch men ố vàng xịt vào cũng sáng trong vắt! Hơn tám ngàn bốn trăm gia đình đã kiểm chứng, hương cam dịu nhẹ cực kì~ an tâm cho da tay! [cta] [sfx:kaching] Duy nhất hôm nay Flash Sale Mua hai tặ~ng một chỉ từ sáu mươ~i ba cành, nhấp ngay giỏ hàng góc trái đặt liền kẻo hết nhé!",
    "video_2_battle_comparison": "[hook] [sfx:whoosh] Bạn vẫn đang chịu đựng mùi nước tẩy nồng nặc và còng lưng chà bồn cầu mỗi tuần sao? [excited] [sfx:fizz] Đổi ngay sang chai xịt bọt tuyết OKCMENG: công nghệ bọt bám chặt trên thành đứng, tự ăn mòn vết bẩn một trăm phần trăm! [sfx:sparkle] Vách kính tắm xỉn màu mấy năm chỉ cần gạt nhẹ một đường là trong veo thấy rõ cả phòng tắm! Vòi Inox rỉ sét xịt vào là sáng choang soi gương được luôn nha! Mùi hương thanh mát dịu nhẹ, nhà có trẻ nhỏ hay người lớn tuổi đều an tâm tuyệt đối! [cta] [sfx:kaching] Combo hai chai đang trợ giá cực kì~ sâu, bấm ngay góc trái màn hình để nhận ưu đãi hôm nay nhé!",
    "video_3_multi_surface_challenge": "[hook] [sfx:whoosh] Thử thách dọn sạ~ch bóng cả nhà tắm trong đúng năm phút chỉ với DUY NHẤT một chai xịt này! [excited] [sfx:fizz] Khu vực một: Bồn cầu ố vàng - xịt bọt tuyết ba mươi giây rồi xả nước, trắng tinh tươm không một tì vết! [sfx:sparkle] Khu vực hai: Vách kính tắm đóng cặn vôi lâu năm - lau nhẹ một lượt là trong vắt như pha lê! Khu vực ba: Sen vòi Inox và sàn gạch ố mốc - phủ bọt xả nước là bóng loáng soi gương được luôn! Khỏi cần mua bốn năm loại chai lọ lỉnh kỉnh tốn kém, một chai OKCMENG là giải quyết tất cả! [cta] [sfx:kaching] Mua combo hai chai nhận ngay quà tặng và freeship tận nhà, bấm giỏ hàng góc trái đặt ngay nhé!"
}

for p_id, full_text in SCRIPTS_DATA.items():
    p_path = os.path.join(PROJECTS_DIR, p_id)
    renders_dir = os.path.join(p_path, "renders")
    os.makedirs(renders_dir, exist_ok=True)
    
    out_wav = os.path.join(renders_dir, f"{p_id}_adam_mastered.wav")
    raw_wav = os.path.join(renders_dir, f"{p_id}_adam_raw.wav")
    
    # Strip tags for pure TTS inference
    clean_speech = re.sub(r'\[(hook|review|asmr|cta|excited|shocked|whisper)\]', '', full_text, flags=re.IGNORECASE)
    clean_speech = re.sub(r'\[sfx:[^\]]+\]', '', clean_speech).strip()
    clean_speech = clean_speech.replace("~", "") # strip wave for clean acoustic model
    
    print(f"\n🎙️ [Vieneu Adam Synthesis] Đang tổng hợp: {p_id}...")
    audio = tts.infer(clean_speech, voice="Adam")
    sf.write(raw_wav, audio, sample_rate, subtype='PCM_16')
    dur = len(audio) / sample_rate
    print(f"✅ Đã tạo giọng đọc thô ({dur:.2f}s, {sample_rate}Hz): {raw_wav}")
    
    # Build mastering ffmpeg filter (EBU R128 loudness normalization)
    cmd = [
        "/opt/homebrew/bin/ffmpeg", "-y",
        "-i", raw_wav,
        "-af", "loudnorm=I=-14.0:TP=-1.0:LRA=7.0",
        "-ar", "48000",
        "-ac", "1",
        out_wav
    ]
    subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
    print(f"🌟 Master Hoàn Chỉnh (-14 LUFS 48kHz): {out_wav} ({os.path.getsize(out_wav)/1024:.1f} KB)")

print("\n🎉 ĐÃ TỔNG HỢP VÀ MASTER TOÀN BỘ 3 AUDIO GIỌNG ADAM THÀNH CÔNG 100%!")
