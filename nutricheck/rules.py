
# ── AKG Permenkes No. 28 Tahun 2019 ─────────────────────────────────────────
# Format: (energi_kkal, protein_g, lemak_g, karbohidrat_g, serat_g)
AKG = {
    ('L', '10-12'): (2000, 50, 65, 300, 28),
    ('P', '10-12'): (1900, 55, 65, 280, 27),
    ('L', '13-15'): (2400, 70, 80, 350, 34),
    ('P', '13-15'): (2050, 65, 70, 300, 29),
    ('L', '16-18'): (2650, 75, 85, 400, 37),
    ('P', '16-18'): (2100, 65, 70, 300, 29),
    ('L', '19-29'): (2650, 65, 75, 430, 37),
    ('P', '19-29'): (2250, 60, 65, 360, 32),
    ('L', '30-49'): (2550, 65, 70, 415, 36),
    ('P', '30-49'): (2150, 60, 60, 340, 30),
    ('L', '50-64'): (2150, 65, 60, 340, 30),
    ('P', '50-64'): (1800, 60, 50, 280, 25),
    ('L', '65-80'): (1800, 64, 50, 275, 25),
    ('P', '65-80'): (1550, 58, 45, 230, 22),
}

def get_group(usia):
    if   10 <= usia <= 12: return '10-12'
    elif 13 <= usia <= 15: return '13-15'
    elif 16 <= usia <= 18: return '16-18'
    elif 19 <= usia <= 29: return '19-29'
    elif 30 <= usia <= 49: return '30-49'
    elif 50 <= usia <= 64: return '50-64'
    elif 65 <= usia <= 80: return '65-80'
    return None

def get_akg(usia, gender):
    grp = get_group(usia)
    if grp is None:
        return None
    key = (gender.upper(), grp)
    if key not in AKG:
        return None
    e, p, l, k, s = AKG[key]
    return {
        'energi': e, 'protein': p, 'lemak': l,
        'karbohidrat': k, 'serat': s,
        'group': grp, 'gender': gender.upper()
    }

THR = 0.70   # ambang batas 70% AKG
THR_LEBIH = 1.10  # kelebihan > 110% AKG

# ── 27 Flat Rules ─────────────────────────────────────────────────────────────
def evaluate_rules(total, akg):
    E  = akg['energi']
    P  = akg['protein']
    L  = akg['lemak']
    KH = akg['karbohidrat']
    S  = akg['serat']
    gender = akg['gender']
    grp    = akg['group']

    te  = total['energi']
    tp  = total['protein']
    tl  = total['lemak']
    tk  = total['karbohidrat']
    ts  = total['serat']

    fired = []

    # ── R01–R04: Kelompok 10–12 tahun ──────────────────────────────────────
    if grp == '10-12':
        if te < E * THR:
            fired.append({
                'rule': 'R01', 'zat': 'Energi',
                'kondisi': f'Usia 10–12 thn AND energi {te:.0f} < {E*THR:.0f} kkal (70% AKG)',
                'status': 'defisiensi',
                'konklusi': 'Defisiensi energi remaja 10–12 tahun',
                'rekomendasi': 'Tambahkan nasi, roti gandum, kentang, pisang, susu fortifikasi ke menu harian',
                'nutrient_col': 'cal'
            })
        if tp < P * THR:
            fired.append({
                'rule': 'R02', 'zat': 'Protein',
                'kondisi': f'Usia 10–12 thn AND protein {tp:.1f} < {P*THR:.1f} g (70% AKG)',
                'status': 'defisiensi',
                'konklusi': 'Defisiensi protein remaja 10–12 tahun',
                'rekomendasi': f'Rekomendasikan ayam, ikan, telur, tempe 3x/hari; target {P}g/hari',
                'nutrient_col': 'prot'
            })
        if tl < L * THR:
            fired.append({
                'rule': 'R03', 'zat': 'Lemak',
                'kondisi': f'Usia 10–12 thn AND lemak {tl:.1f} < {L*THR:.1f} g (70% AKG)',
                'status': 'defisiensi',
                'konklusi': 'Defisiensi lemak remaja 10–12 tahun',
                'rekomendasi': 'Tambahkan alpukat, kacang, susu full-fat, ikan salmon ke menu',
                'nutrient_col': 'fat'
            })
        if ts < S * THR:
            fired.append({
                'rule': 'R04', 'zat': 'Serat',
                'kondisi': f'Usia 10–12 thn AND serat {ts:.1f} < {S*THR:.1f} g (70% AKG)',
                'status': 'defisiensi',
                'konklusi': 'Defisiensi serat remaja 10–12 tahun',
                'rekomendasi': 'Konsumsi sayur 3 porsi + buah 2 porsi/hari; ganti nasi putih dengan nasi merah',
                'nutrient_col': 'fiber'
            })

    # ── R05–R08: Kelompok 13–18 tahun ──────────────────────────────────────
    elif grp in ('13-15', '16-18'):
        usia_range = '13–15' if grp == '13-15' else '16–18'
        if te < E * THR:
            fired.append({
                'rule': 'R05', 'zat': 'Energi',
                'kondisi': f'Usia {usia_range} thn AND {gender} AND energi {te:.0f} < {E*THR:.0f} kkal',
                'status': 'defisiensi',
                'konklusi': f'Defisiensi energi remaja {gender} {usia_range} tahun',
                'rekomendasi': 'Jangan skip sarapan; tambahkan 2x camilan bergizi; nasi, roti, kentang, oatmeal',
                'nutrient_col': 'cal'
            })
        if tp < P * THR:
            fired.append({
                'rule': 'R06', 'zat': 'Protein',
                'kondisi': f'Usia {usia_range} thn AND {gender} AND protein {tp:.1f} < {P*THR:.1f} g',
                'status': 'defisiensi',
                'konklusi': f'Defisiensi protein remaja {gender} {usia_range} tahun',
                'rekomendasi': f'Rekomendasikan ayam, ikan tuna, daging sapi lean, telur, susu; target {P}g/hari',
                'nutrient_col': 'prot'
            })
        if tl < L * THR:
            fired.append({
                'rule': 'R07', 'zat': 'Lemak',
                'kondisi': f'Usia {usia_range} thn AND {gender} AND lemak {tl:.1f} < {L*THR:.1f} g',
                'status': 'defisiensi',
                'konklusi': f'Defisiensi lemak remaja {gender} {usia_range} tahun',
                'rekomendasi': 'Tambahkan alpukat, kacang almond, keju, ikan salmon ke menu harian',
                'nutrient_col': 'fat'
            })
        if ts < S * THR:
            fired.append({
                'rule': 'R08', 'zat': 'Serat',
                'kondisi': f'Usia {usia_range} thn AND {gender} AND serat {ts:.1f} < {S*THR:.1f} g',
                'status': 'defisiensi',
                'konklusi': f'Defisiensi serat remaja {gender} {usia_range} tahun',
                'rekomendasi': 'Konsumsi sayur hijau, buah, kacang-kacangan minimal 5 porsi/hari',
                'nutrient_col': 'fiber'
            })

    # ── R09–R13: Kelompok 19–29 tahun ──────────────────────────────────────
    elif grp == '19-29':
        if te < E * THR:
            fired.append({
                'rule': 'R09', 'zat': 'Energi',
                'kondisi': f'Usia 19–29 thn AND {gender} AND energi {te:.0f} < {E*THR:.0f} kkal',
                'status': 'defisiensi',
                'konklusi': f'Defisiensi energi dewasa muda {gender} 19–29 tahun',
                'rekomendasi': 'Tambahkan nasi, pasta, roti gandum, kacang; jangan skip makan siang',
                'nutrient_col': 'cal'
            })
        if tp < P * THR:
            fired.append({
                'rule': 'R10', 'zat': 'Protein',
                'kondisi': f'Usia 19–29 thn AND {gender} AND protein {tp:.1f} < {P*THR:.1f} g',
                'status': 'defisiensi',
                'konklusi': f'Defisiensi protein dewasa muda {gender} 19–29 tahun',
                'rekomendasi': f'Konsumsi ayam, ikan, tahu, tempe, telur; target {P}g/hari',
                'nutrient_col': 'prot'
            })
        if tl < L * THR:
            fired.append({
                'rule': 'R11', 'zat': 'Lemak',
                'kondisi': f'Usia 19–29 thn AND {gender} AND lemak {tl:.1f} < {L*THR:.1f} g',
                'status': 'defisiensi',
                'konklusi': f'Defisiensi lemak dewasa muda {gender} 19–29 tahun',
                'rekomendasi': 'Tambahkan alpukat, kacang-kacangan, minyak zaitun, ikan berlemak ke menu',
                'nutrient_col': 'fat'
            })
        if tk < KH * THR:
            fired.append({
                'rule': 'R12', 'zat': 'Karbohidrat',
                'kondisi': f'Usia 19–29 thn AND {gender} AND KH {tk:.0f} < {KH*THR:.0f} g',
                'status': 'defisiensi',
                'konklusi': f'Defisiensi karbohidrat dewasa muda {gender} 19–29 tahun',
                'rekomendasi': 'Pastikan nasi/roti/ubi/kentang tersedia di setiap waktu makan utama',
                'nutrient_col': 'carb'
            })
        if ts < S * THR:
            fired.append({
                'rule': 'R13', 'zat': 'Serat',
                'kondisi': f'Usia 19–29 thn AND {gender} AND serat {ts:.1f} < {S*THR:.1f} g',
                'status': 'defisiensi',
                'konklusi': f'Defisiensi serat dewasa muda {gender} 19–29 tahun',
                'rekomendasi': 'Konsumsi sayur 3 porsi + buah 2 porsi/hari; nasi merah; kacang-kacangan',
                'nutrient_col': 'fiber'
            })

    # ── R14–R17: Kelompok 30–49 tahun ──────────────────────────────────────
    elif grp == '30-49':
        if te < E * THR:
            fired.append({
                'rule': 'R14', 'zat': 'Energi',
                'kondisi': f'Usia 30–49 thn AND {gender} AND energi {te:.0f} < {E*THR:.0f} kkal',
                'status': 'defisiensi',
                'konklusi': f'Defisiensi energi dewasa {gender} 30–49 tahun',
                'rekomendasi': 'Pola makan 3x sehari teratur; tambah karbohidrat kompleks; jangan skip makan',
                'nutrient_col': 'cal'
            })
        if tp < P * THR:
            fired.append({
                'rule': 'R15', 'zat': 'Protein',
                'kondisi': f'Usia 30–49 thn AND {gender} AND protein {tp:.1f} < {P*THR:.1f} g',
                'status': 'defisiensi',
                'konklusi': f'Defisiensi protein dewasa {gender} 30–49 tahun',
                'rekomendasi': f'Rekomendasikan ikan, ayam, kacang-kacangan; target {P}g/hari; perhatikan kesehatan otot',
                'nutrient_col': 'prot'
            })
        if tl < L * THR:
            fired.append({
                'rule': 'R16', 'zat': 'Lemak',
                'kondisi': f'Usia 30–49 thn AND {gender} AND lemak {tl:.1f} < {L*THR:.1f} g',
                'status': 'defisiensi',
                'konklusi': f'Defisiensi lemak dewasa {gender} 30–49 tahun',
                'rekomendasi': 'Tambahkan alpukat, kacang, minyak zaitun; pilih lemak tak jenuh',
                'nutrient_col': 'fat'
            })
        if tk < KH * THR:
            fired.append({
                'rule': 'R17a', 'zat': 'Karbohidrat',
                'kondisi': f'Usia 30–49 thn AND {gender} AND KH {tk:.0f} < {KH*THR:.0f} g',
                'status': 'defisiensi',
                'konklusi': f'Defisiensi karbohidrat dewasa {gender} 30–49 tahun',
                'rekomendasi': 'Pilih karbohidrat kompleks: nasi merah, roti gandum, ubi, quinoa',
                'nutrient_col': 'carb'
            })
        if ts < S * THR:
            fired.append({
                'rule': 'R17', 'zat': 'Serat',
                'kondisi': f'Usia 30–49 thn AND {gender} AND serat {ts:.1f} < {S*THR:.1f} g',
                'status': 'defisiensi',
                'konklusi': f'Defisiensi serat dewasa {gender} 30–49 tahun',
                'rekomendasi': 'Sayur, buah, oatmeal harian; turunkan risiko penyakit jantung dan diabetes',
                'nutrient_col': 'fiber'
            })

    # ── R18–R21: Kelompok 50–64 tahun ──────────────────────────────────────
    elif grp == '50-64':
        if te < E * THR:
            fired.append({
                'rule': 'R18', 'zat': 'Energi',
                'kondisi': f'Usia 50–64 thn AND {gender} AND energi {te:.0f} < {E*THR:.0f} kkal',
                'status': 'defisiensi',
                'konklusi': f'Defisiensi energi {gender} 50–64 tahun',
                'rekomendasi': 'Asupan kalori cukup penting untuk cegah sarkopenia; makanan bergizi padat kalori',
                'nutrient_col': 'cal'
            })
        if tp < P * THR:
            fired.append({
                'rule': 'R19', 'zat': 'Protein',
                'kondisi': f'Usia 50–64 thn AND {gender} AND protein {tp:.1f} < {P*THR:.1f} g',
                'status': 'defisiensi',
                'konklusi': f'Defisiensi protein {gender} 50–64 tahun – risiko sarkopenia',
                'rekomendasi': f'Penting! Konsumsi ikan, ayam, tempe, tahu, telur; target {P}g/hari untuk jaga massa otot',
                'nutrient_col': 'prot'
            })
        if tl < L * THR:
            fired.append({
                'rule': 'R20', 'zat': 'Lemak',
                'kondisi': f'Usia 50–64 thn AND {gender} AND lemak {tl:.1f} < {L*THR:.1f} g',
                'status': 'defisiensi',
                'konklusi': f'Defisiensi lemak {gender} 50–64 tahun',
                'rekomendasi': 'Tambahkan lemak sehat: alpukat, kacang almond, ikan berlemak, minyak zaitun',
                'nutrient_col': 'fat'
            })
        if ts < S * THR:
            fired.append({
                'rule': 'R21', 'zat': 'Serat',
                'kondisi': f'Usia 50–64 thn AND {gender} AND serat {ts:.1f} < {S*THR:.1f} g',
                'status': 'defisiensi',
                'konklusi': f'Defisiensi serat {gender} 50–64 tahun',
                'rekomendasi': 'Sayur 4 porsi/hari; cegah konstipasi, diabetes tipe 2, dan kanker kolon',
                'nutrient_col': 'fiber'
            })

    # ── R22–R24: Kelompok 65–80 tahun ──────────────────────────────────────
    elif grp == '65-80':
        if te < E * THR:
            fired.append({
                'rule': 'R22', 'zat': 'Energi',
                'kondisi': f'Usia 65–80 thn AND {gender} AND energi {te:.0f} < {E*THR:.0f} kkal',
                'status': 'defisiensi',
                'konklusi': f'Defisiensi energi lansia {gender} 65–80 tahun – PERHATIAN',
                'rekomendasi': 'Makanan padat gizi mudah dicerna; sup, bubur, puding bergizi tinggi; konsultasi ahli gizi',
                'nutrient_col': 'cal'
            })
        if tp < P * THR:
            fired.append({
                'rule': 'R23', 'zat': 'Protein',
                'kondisi': f'Usia 65–80 thn AND {gender} AND protein {tp:.1f} < {P*THR:.1f} g',
                'status': 'defisiensi',
                'konklusi': f'Defisiensi protein lansia {gender} 65–80 tahun – KRITIS (risiko sarkopenia tinggi)',
                'rekomendasi': f'PRIORITAS UTAMA: ikan, telur, susu, tempe setiap makan; target {P}g/hari; tekstur lunak',
                'nutrient_col': 'prot'
            })
        if ts < S * THR:
            fired.append({
                'rule': 'R24', 'zat': 'Serat',
                'kondisi': f'Usia 65–80 thn AND {gender} AND serat {ts:.1f} < {S*THR:.1f} g',
                'status': 'defisiensi',
                'konklusi': f'Defisiensi serat lansia {gender} 65–80 tahun',
                'rekomendasi': 'Sayur lunak, buah lunak, oatmeal; cegah konstipasi yang umum pada lansia',
                'nutrient_col': 'fiber'
            })

    # ── R25: Kelebihan energi (semua kelompok) ──────────────────────────────
    if te > E * THR_LEBIH:
        fired.append({
            'rule': 'R25', 'zat': 'Energi',
            'kondisi': f'Energi {te:.0f} > {E*THR_LEBIH:.0f} kkal (110% AKG) – KELEBIHAN',
            'status': 'lebih',
            'konklusi': 'Kelebihan asupan energi – risiko kegemukan/obesitas',
            'rekomendasi': 'Kurangi karbohidrat sederhana (gula, minuman manis) dan lemak jenuh; tingkatkan aktivitas fisik 30 menit/hari',
            'nutrient_col': None
        })

    # ── R26: Protein berlebih ────────────────────────────────────────────────
    if tp > P * 1.5:
        fired.append({
            'rule': 'R26', 'zat': 'Protein',
            'kondisi': f'Protein {tp:.1f} > {P*1.5:.1f} g (150% AKG) – BERLEBIH',
            'status': 'lebih',
            'konklusi': 'Asupan protein berlebih',
            'rekomendasi': 'Seimbangkan dengan karbohidrat kompleks dan sayuran; protein berlebih dapat membebani ginjal',
            'nutrient_col': None
        })

    # ── R27: Status gizi optimal ─────────────────────────────────────────────
    all_ok = (
        te >= E * THR and tp >= P * THR and tl >= L * THR and
        tk >= KH * THR and ts >= S * THR and
        te <= E * THR_LEBIH
    )
    if all_ok:
        fired.append({
            'rule': 'R27', 'zat': 'Semua',
            'kondisi': 'Semua zat gizi makro >= 70% AKG dan energi <= 110% AKG',
            'status': 'optimal',
            'konklusi': 'Status Gizi OPTIMAL – Pertahankan!',
            'rekomendasi': 'Lanjutkan pola makan seimbang; variasikan sumber pangan; aktivitas fisik rutin; pemeriksaan gizi berkala',
            'nutrient_col': None
        })

    # Jika tidak ada rule aktif sama sekali (semua >70% tapi ada kelebihan minor)
    if not fired:
        def_rules = [r for r in fired if r['status'] == 'defisiensi']
        if not def_rules:
            fired.append({
                'rule': 'R27', 'zat': 'Semua',
                'kondisi': 'Semua zat gizi >= 70% AKG',
                'status': 'baik',
                'konklusi': 'Status Gizi Baik',
                'rekomendasi': 'Pertahankan pola makan seimbang dan variasikan sumber pangan',
                'nutrient_col': None
            })

    return fired


def calculate_totals(food_list):
    """food_list: [{name, porsi_gram}, ...]"""
    from data_processor import get_food_nutrition
    total = {'energi': 0, 'protein': 0, 'lemak': 0, 'karbohidrat': 0, 'serat': 0}
    details = []
    for item in food_list:
        gizi = get_food_nutrition(item['name'])
        if not gizi:
            continue
        f = item['porsi'] / 100.0
        contrib = {
            'name':   gizi['name'],
            'porsi':  item['porsi'],
            'energi': round(gizi['cal']  * f, 1),
            'protein':round(gizi['prot'] * f, 1),
            'lemak':  round(gizi['fat']  * f, 1),
            'karbohidrat': round(gizi['carb']  * f, 1),
            'serat':  round(gizi['fiber']* f, 1),
        }
        for k in ['energi','protein','lemak','karbohidrat','serat']:
            total[k] += contrib[k]
        details.append(contrib)
    for k in total:
        total[k] = round(total[k], 1)
    return total, details


def calculate_pct(total, akg):
    pct = {}
    for k in ['energi','protein','lemak','karbohidrat','serat']:
        akg_val = akg[k]
        pct[k] = round(total[k] / akg_val * 100, 1) if akg_val > 0 else 0
    return pct
