import os
import shutil
import random
import re
from pathlib import Path
from tkinter import Tk, filedialog, messagebox
from datetime import datetime

def select_folder(title):
    """フォルダを選択するダイアログを表示"""
    root = Tk()
    root.withdraw()
    folder_path = filedialog.askdirectory(title=title)
    root.destroy()
    return folder_path

def find_tja_ogg_pairs(reference_folder):
    """参照フォルダから TJA と ogg のペアを探す"""
    pairs = []
    
    # 参照フォルダの直下のサブフォルダを探索
    for item in os.listdir(reference_folder):
        item_path = os.path.join(reference_folder, item)
        
        if not os.path.isdir(item_path):
            continue
        
        # サブフォルダ内の TJA ファイルを探す
        tja_files = [f for f in os.listdir(item_path) if f.endswith('.tja')]
        
        for tja_file in tja_files:
            tja_path = os.path.join(item_path, tja_file)
            # 対応する ogg ファイルを探す
            ogg_name = tja_file.replace('.tja', '.ogg')
            ogg_path = os.path.join(item_path, ogg_name)
            
            if os.path.exists(ogg_path):
                pairs.append({
                    'tja_path': tja_path,
                    'ogg_path': ogg_path,
                    'tja_name': tja_file,
                    'ogg_name': ogg_name,
                    'base_name': tja_file.replace('.tja', '')
                })
    
    return pairs

def count_1234_in_tja(tja_path):
    """TJAファイル内の #START 以降のカンマまでの 1,2,3,4 の個数をカウント"""
    try:
        with open(tja_path, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()
        
        # #START を探す
        start_idx = content.find('#START')
        if start_idx == -1:
            return 0
        
        # #START 以降のテキストを取得
        after_start = content[start_idx + 6:]
        
        # カンマが出現する前までの文字列を抽出
        match = re.search(r'[1-4]+(?=,)', after_start)
        if not match:
            return 0
        
        # 1, 2, 3, 4 の個数をカウント
        count = sum(1 for c in match.group(0) if c in '1234')
        return count
    except Exception as e:
        print(f"Error reading {tja_path}: {e}")
        return 0

def count_zeros_between_7_8(tja_path):
    """TJAファイル内で 7 と 8 に挟まれた 0 の個数をカウント"""
    try:
        with open(tja_path, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()
        
        # 7 から 8 までの間にある 0 をカウント
        # 複数の 7...8 パターンに対応
        total_zeros = 0
        
        # 7 と 8 の位置を探す
        pos = 0
        while True:
            seven_pos = content.find('7', pos)
            if seven_pos == -1:
                break
            
            eight_pos = content.find('8', seven_pos + 1)
            if eight_pos == -1:
                break
            
            # 7 と 8 の間の 0 をカウント
            between = content[seven_pos + 1:eight_pos]
            zeros = between.count('0')
            total_zeros += zeros
            
            pos = eight_pos + 1
        
        return total_zeros
    except Exception as e:
        print(f"Error reading {tja_path}: {e}")
        return 0

def calculate_exam1_values(tja_path):
    """EXAM1の数値を計算"""
    count_1234 = count_1234_in_tja(tja_path)
    
    # 3~4% をランダムに選択
    percentage = random.uniform(0.03, 0.04)
    first_value = round(count_1234 * percentage)
    
    # 60%
    second_value = round(first_value * 0.6)
    
    return first_value, second_value

def calculate_exam3_values(tja_path):
    """EXAM3の数値を計算"""
    zeros_count = count_zeros_between_7_8(tja_path)
    
    # × 2
    first_value = zeros_count * 2
    
    # × 1.2倍
    second_value = round(first_value * 1.2)
    
    return first_value, second_value

def calculate_gauge_values():
    """GAUGEの数値を計算"""
    first_value = random.randint(95, 100)
    second_value = 100
    
    return first_value, second_value

def calculate_exam2_values():
    """EXAM2の数値を計算"""
    first_value = random.randint(7, 15)
    
    # 50% 繰り下げ
    second_value = int(first_value * 0.5)
    
    return first_value, second_value

def generate_dan_file(selected_songs, output_folder):
    """
    selected_songs: [{'tja_path': ..., 'base_name': ...}, ...]
    """
    dan_content = "[1ST]\n"
    dan_content += f"TJA:{selected_songs[0]['base_name']}.tja\n"
    exam1_1, exam1_2 = calculate_exam1_values(selected_songs[0]['tja_path'])
    dan_content += f"EXAM1:jg,{exam1_1},{exam1_2},l\n"
    exam3_1, exam3_2 = calculate_exam3_values(selected_songs[0]['tja_path'])
    dan_content += f"EXAM3:r,{exam3_1},{exam3_2},m\n"
    dan_content += "COURSE:Oni\n"
    dan_content += "NEXT\n\n"
    
    dan_content += "[2ND]\n"
    dan_content += f"TJA:{selected_songs[1]['base_name']}.tja\n"
    exam1_1, exam1_2 = calculate_exam1_values(selected_songs[1]['tja_path'])
    dan_content += f"EXAM1:jg,{exam1_1},{exam1_2},l\n"
    exam3_1, exam3_2 = calculate_exam3_values(selected_songs[1]['tja_path'])
    dan_content += f"EXAM3:r,{exam3_1},{exam3_2},m\n"
    dan_content += "COURSE:Oni\n"
    dan_content += "NEXT\n\n"
    
    dan_content += "[3RD]\n"
    dan_content += f"TJA:{selected_songs[2]['base_name']}.tja\n"
    exam1_1, exam1_2 = calculate_exam1_values(selected_songs[2]['tja_path'])
    dan_content += f"EXAM1:jg,{exam1_1},{exam1_2},l\n"
    exam3_1, exam3_2 = calculate_exam3_values(selected_songs[2]['tja_path'])
    dan_content += f"EXAM3:r,{exam3_1},{exam3_2},m\n"
    dan_content += "COURSE:Oni\n"
    dan_content += "NEXT\n\n"
    
    dan_content += "[Common]\n"
    dan_content += "MAINTITLE:ランダム段位\n"
    gauge_1, gauge_2 = calculate_gauge_values()
    dan_content += f"GAUGE:{gauge_1},{gauge_2}\n"
    exam2_1, exam2_2 = calculate_exam2_values()
    dan_content += f"EXAM2:jb,{exam2_1},{exam2_2},l\n"
    
    # .dan ファイルを生成
    dan_path = os.path.join(output_folder, "ランダム段位.dan")
    with open(dan_path, 'w', encoding='utf-8') as f:
        f.write(dan_content)
    
    return dan_path

def main():
    # 参照フォルダを選択
    reference_folder = select_folder("参照フォルダを選択してください")
    if not reference_folder:
        messagebox.showwarning("キャンセル", "参照フォルダが選択されませんでした")
        return
    
    # TJA と ogg のペアを探す
    pairs = find_tja_ogg_pairs(reference_folder)
    
    if len(pairs) < 3:
        messagebox.showerror("エラー", f"3曲以上のペアが見つかりません（見つかった曲: {len(pairs)}曲）")
        return
    
    # 3曲ランダムに選択
    selected_songs = random.sample(pairs, 3)
    
    # 出力フォルダを選択
    output_base_folder = select_folder("出力フォルダを選択してください")
    if not output_base_folder:
        messagebox.showwarning("キャンセル", "出力フォルダが選択されませんでした")
        return
    
    # ランダム段位フォルダを作成
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_folder = os.path.join(output_base_folder, f"ランダム段位_{timestamp}")
    os.makedirs(output_folder, exist_ok=True)
    
    # TJA と ogg ファイルをコピー
    for song in selected_songs:
        shutil.copy(song['tja_path'], os.path.join(output_folder, song['tja_name']))
        shutil.copy(song['ogg_path'], os.path.join(output_folder, song['ogg_name']))
    
    # .dan ファイルを生成
    generate_dan_file(selected_songs, output_folder)
    
    messagebox.showinfo("成功", f"ランダム段位が生成されました！\n\n出力先: {output_folder}")

if __name__ == "__main__":
    main()
