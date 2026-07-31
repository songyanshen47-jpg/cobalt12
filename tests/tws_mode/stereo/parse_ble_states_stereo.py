import os
import json

def get_val(results, fc, ac):
    for item in results:
        if item["FC"] == fc and item["AC"] == ac:
            return item["DATA"]
    return None

def get_switch(results, fc, ac):
    val = get_val(results, fc, ac)
    if val == "00": return "OFF"
    elif val == "01": return "ON"
    elif val == "02": return "LIMIT"
    elif val == "FF": return "Unknown"
    return "Unknown"



def decode_enable(val):
    if not val or val == "Error": return "Unknown"
    if val == "FF": return "ON"
    if val == "00": return "OFF"
    return "Unknown"

def decode_mute(val):
    if not val or val == "Error": return "Unknown"
    if val == "FF": return "MUTE"
    if val == "00": return "UNMUTE"
    return "Unknown"

def decode_db(val):
    if not val or val == "Error": return "Unknown"
    try:
        v = int(val, 16)
        db = v / 10.0 - 100.0
        if db.is_integer():
            return f"{int(db)} dB"
        return f"{db:.1f} dB"
    except:
        return "Unknown"

def decode_hz(val):
    if not val or val == "Error": return "Unknown"
    try:
        v = int(val, 16)
        return f"{v} Hz"
    except:
        return "Unknown"

def decode_q(val):
    if not val: return "Unknown"
    if val == "00": return "0.3"
    elif val == "01": return "0.4"
    elif val == "02": return "0.5"
    elif val == "03": return "0.6"
    elif val == "04": return "0.7"
    elif val == "05": return "0.8"
    elif val == "06": return "0.9"
    elif val == "07": return "1.0"
    elif val == "08": return "1.25"
    elif val == "09": return "1.5"
    elif val == "0A": return "2.0"
    elif val == "0B": return "2.5"
    elif val == "0C": return "3.15"
    elif val == "0D": return "4.0"
    elif val == "0E": return "5.0"
    elif val == "0F": return "6.3"
    elif val == "10": return "8.0"
    elif val == "11": return "10.0"
    elif val == "12": return "12.6"
    return "Unknown"

def decode_delay(val):
    if not val: return "Unknown"
    v = int(val, 16)
    m = round(v * 0.1, 1)
    ms = round(v * 0.294, 1)
    return f"{m}m/{ms}ms"

def decode_ms(val):
    if not val: return "Unknown"
    v = int(val, 16)
    return f"{v * 10} ms"

def parse_target_data(results, fcs):
    # fcs is a dict: {"CH1": "20", "CH2": "21", "BT": "22", "Master": "40", "Setting": "10"}
    out = {}
    
    # CH1 & CH2
    for ch_name in ["CH1", "CH2"]:
        fc = fcs.get(ch_name)
        if not fc: continue
        ch = {}
        ch["Volume"] = decode_db(get_val(results, fc, "01"))
        ch["Mute"] = decode_mute(get_val(results, fc, "02"))
        ch["EQ Switch"] = decode_enable(get_val(results, fc, "03"))
        
        mode_val = get_val(results, fc, "04")
        if mode_val == "00": ch["EQ Mode"] = "Custom"
        elif mode_val == "01": ch["EQ Mode"] = "Line"
        elif mode_val == "02": ch["EQ Mode"] = "Vocal"
        else: ch["EQ Mode"] = "Unknown"
        
        ch["Point_LC"] = {
            "Switch": decode_enable(get_val(results, fc, "08")),
            "Hz": decode_hz(get_val(results, fc, "07"))
        }
        ch["Point_1"] = {
            "Switch": decode_enable(get_val(results, fc, "0B")),
            "Hz": decode_hz(get_val(results, fc, "09")),
            "Gain": decode_db(get_val(results, fc, "0A"))
        }
        ch["Point_2"] = {
            "Switch": decode_enable(get_val(results, fc, "0F")),
            "Hz": decode_hz(get_val(results, fc, "0C")),
            "Gain": decode_db(get_val(results, fc, "0D")),
            "Q": decode_q(get_val(results, fc, "0E"))
        }
        ch["Point_3"] = {
            "Switch": decode_enable(get_val(results, fc, "13")),
            "Hz": decode_hz(get_val(results, fc, "10")),
            "Gain": decode_db(get_val(results, fc, "11")),
            "Q": decode_q(get_val(results, fc, "12"))
        }
        ch["Point_4"] = {
            "Switch": decode_enable(get_val(results, fc, "16")),
            "Hz": decode_hz(get_val(results, fc, "14")),
            "Gain": decode_db(get_val(results, fc, "15"))
        }
        ch["Treble"] = decode_db(get_val(results, fc, "05"))
        ch["Bass"] = decode_db(get_val(results, fc, "06"))
        
        # 处理 Vocal / Line 模式下的固定参数覆盖
        if ch["EQ Mode"] == "Vocal":
            ch["Point_LC"] = {"Switch": "ON", "Hz": "100 Hz"}
            ch["Point_1"] = {"Switch": "ON", "Hz": "20 Hz", "Gain": "0 dB"}
            ch["Point_2"] = {"Switch": "ON", "Hz": "158 Hz", "Gain": "-6 dB", "Q": "1.0"}
            ch["Point_3"] = {"Switch": "ON", "Hz": "3300 Hz", "Gain": "4 dB", "Q": "1.5"}
            ch["Point_4"] = {"Switch": "ON", "Hz": "18300 Hz", "Gain": "-12 dB"}
        elif ch["EQ Mode"] == "Line":
            ch["Point_LC"] = {"Switch": "OFF", "Hz": "20 Hz"}
            ch["Point_1"] = {"Switch": "OFF", "Hz": "112 Hz", "Gain": "0 dB"}
            ch["Point_2"] = {"Switch": "OFF", "Hz": "250 Hz", "Gain": "0 dB", "Q": "12.6"}
            ch["Point_3"] = {"Switch": "OFF", "Hz": "500 Hz", "Gain": "0 dB", "Q": "12.6"}
            ch["Point_4"] = {"Switch": "OFF", "Hz": "1000 Hz", "Gain": "0 dB"}
            
        out[ch_name] = ch

    # BT
    if "BT" in fcs:
        fc = fcs["BT"]
        bt = {}
        bt["Volume"] = decode_db(get_val(results, fc, "01"))
        bt["Mute"] = decode_mute(get_val(results, fc, "02"))
        bt["Treble"] = decode_db(get_val(results, fc, "03"))
        bt["Bass"] = decode_db(get_val(results, fc, "04"))
        out["BT"] = bt
    
    # Master
    fc = fcs.get("Master")
    if fc:
        master = {}
        master["Volume"] = decode_db(get_val(results, fc, "01"))
        
        mute_val = get_val(results, fc, "04")
        if mute_val == "FF": master["Mute"] = "MUTE"
        elif mute_val == "00": master["Mute"] = "UNMUTE"
        else: master["Mute"] = "Unknown"
        
        m_mode = get_val(results, fc, "02")
        if m_mode == "00": master["Mode"] = "Normal"
        elif m_mode == "01": master["Mode"] = "Live"
        elif m_mode == "02": master["Mode"] = "Club"
        elif m_mode == "03": master["Mode"] = "Speech"
        else: master["Mode"] = "Unknown"
        
        m_loc = get_val(results, fc, "06")
        if m_loc == "00": master["Location"] = "Pole"
        elif m_loc == "01": master["Location"] = "Monitor"
        elif m_loc == "02": master["Location"] = "Bracket"
        else: master["Location"] = "Unknown"
        
        master["Delay"] = decode_delay(get_val(results, fc, "03"))
        master["HPF"] = decode_hz(get_val(results, fc, "05"))
        out["Master"] = master
        
        # Ducking (uses same FC as Master)
        ducking = {}
        ducking["Switch"] = get_switch(results, fc, "07")
        
        d_src = get_val(results, fc, "08")
        if d_src == "00": ducking["Source"] = "CH1"
        elif d_src == "01": ducking["Source"] = "CH2"
        elif d_src == "02": ducking["Source"] = "CH1+CH2"
        else: ducking["Source"] = "Unknown"
        
        ducking["Threshold"] = decode_db(get_val(results, fc, "09"))
        ducking["Range"] = decode_db(get_val(results, fc, "0A")).replace("-", "") if get_val(results, fc, "0A") else "Unknown"
        ducking["Release"] = decode_ms(get_val(results, fc, "0B"))
        out["Ducking"] = ducking
    
    # Setting
    fc = fcs.get("Setting")
    if fc:
        setting = {}
        dim_val = get_val(results, fc, "06")
        if dim_val == "00": setting["Auto Dim"] = "ON"
        elif dim_val == "01": setting["Auto Dim"] = "OFF"
        else: setting["Auto Dim"] = "Unknown"
        
        led_val = get_val(results, fc, "04")
        if led_val == "00": setting["Front LED"] = "On"
        elif led_val == "01": setting["Front LED"] = "Off"
        elif led_val == "02": setting["Front LED"] = "Limit"
        else: setting["Front LED"] = "Unknown"
        
        out_val = get_val(results, fc, "05")
        if out_val == "00": setting["Output Mode"] = "Mixout"
        elif out_val == "01": setting["Output Mode"] = "Linkout"
        else: setting["Output Mode"] = "Unknown"
        
        out["Setting"] = setting
    
    return out

def generate_json_from_states(results):
    primary_fcs = {"CH1": "20", "CH2": "21"}
    secondary_fcs = {"CH1": "23", "CH2": "24"}
    global_fcs = {"BT": "22", "Master": "40", "Setting": "10"}
    
    # parse_target_data only needs fcs
    primary_ch = parse_target_data(results, primary_fcs)
    secondary_ch = parse_target_data(results, secondary_fcs)
    global_data = parse_target_data(results, global_fcs)
    
    out = {
        "Primary": primary_ch,
        "Secondary": secondary_ch,
        "BT": global_data.get("BT", {}),
        "Master": global_data.get("Master", {}),
        "Ducking": global_data.get("Ducking", {}),
        "Setting": global_data.get("Setting", {})
    }
    return out

def parse_latest_ble_states(csv_path, start_line=0):
    if not os.path.exists(csv_path):
        print(f"❌ 找不到文件: {csv_path}")
        return

    seen_fc_ac = set()
    results = []

    print(f"📂 开始读取并反向解析: {csv_path} (起始行: {start_line})")
    
    with open(csv_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()
        
    if start_line > 0:
        lines = lines[start_line:]

    for line in reversed(lines):
        line = line.strip()
        if not line:
            continue
            
        parts = line.split(',')
        packet = None
        for p in parts:
            p = p.strip()
            if len(p) >= 12 and p.startswith("44") and p.endswith("59"):
                packet = p
                break
                
        if not packet:
            continue

        fc = packet[2:4]
        ac = packet[4:6]
        
        fc_ac_key = (fc, ac)
        
        if fc_ac_key not in seen_fc_ac:
            seen_fc_ac.add(fc_ac_key)
            
            try:
                pkt_len = int(packet[6:8], 16)
                pkt_data = packet[8:8 + (pkt_len * 2)]
            except:
                pkt_data = "Error"
                
            results.append({
                "FC": fc,
                "AC": ac,
                "DATA": pkt_data,
                "Packet": packet,
                "RawLine": line
            })

    output_str = "\n" + "="*50 + "\n"
    output_str += "🎯 最新状态快照 (按最近活跃顺序排列):\n"
    output_str += "="*50 + "\n"
    output_str += f"{'功能码(FC)':<12} | {'地址码(AC)':<12} | {'数据 (DATA)':<12} | {'完整数据包(Packet)'}\n"
    output_str += "-" * 50 + "\n"
    
    results_sorted = sorted(results, key=lambda x: (x["FC"], x["AC"]))
    
    for item in results_sorted:
        output_str += f"  {item['FC']:<10} |   {item['AC']:<10} |   {item['DATA']:<10} | {item['Packet']}\n"
        
    output_str += "="*50 + "\n"
    output_str += f"✅ 共提取出 {len(results)} 个独立的控制指令当前状态！\n"

    print(output_str)

    parsed_json_obj = generate_json_from_states(results)
    parsed_json_str = json.dumps(parsed_json_obj, indent=4, ensure_ascii=False)
    
    print("\n" + "="*60)
    print("📋 协议解析结果 JSON：")
    print("="*60)
    print(parsed_json_str)
    
    json_save_path = "offline_parsed_parameters.json"
    with open(json_save_path, "w", encoding="utf-8") as f:
        f.write(parsed_json_str)
    
    print(f"\n💾 JSON 结果已保存至: {json_save_path}")

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--start-line", type=int, default=0, help="从文件的哪一行开始截取读取")
    args = parser.parse_args()
    
    csv_file_path = "bt_data/write_data.csv"
    parse_latest_ble_states(csv_file_path, args.start_line)
