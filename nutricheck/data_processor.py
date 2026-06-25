import pandas as pd
import re
import os

# ── Parse numeric value from strings like "9.17 g", "2.8 mcg", "381" ──────
def parse_num(val):
    if pd.isna(val): return 0.0
    m = re.search(r'[\d.]+', str(val))
    return float(m.group()) if m else 0.0

# ── Food Category Blacklists ────────────────────────────────────────────────
BLACKLIST_ALL = [
    'fish oil', 'oil, ', ', oil', 'vegetable oil', 'soybean oil',
    'fat, ', ', fat', 'tallow', 'lard', 'blubber', 'shortening',
    'leavening', 'baking powder', 'baking soda',
    'spices, ', 'spice,', 'seasoning,',
    'energy drink', 'red bull', 'monster',
    'supplement', 'protein powder', 'whey protein isolate',
    'whale', 'suet', 'drippings',
    'gelatin, dry', 'gelatin, unsweetened',
    'corn bran, crude', 'seed gums', 'gums,',
    'salt, table', 'salt, sea', 'table salt',
    'soy protein isolate', 'egg white, dried, powder',
    'spearmint, dried', 'thyme, dried', 'basil, dried',
]

BLACKLIST_UNDER18 = BLACKLIST_ALL + [
    'wine', 'beer', 'sake', 'whiskey', 'vodka',
    'spirit', 'liquor', 'rum,', 'gin,', 'brandy',
    'champagne', 'malt beverage',
    'swordfish', 'shark', 'tilefish', 'king mackerel',
]

def is_blacklisted(name, usia):
    n = str(name).lower()
    bl = BLACKLIST_UNDER18 if usia < 18 else BLACKLIST_ALL
    return any(kw in n for kw in bl)

# ── Load and process dataset ────────────────────────────────────────────────
def load_dataset():
    path = os.path.join(os.path.dirname(__file__), 'data', 'nutrition.csv')
    df = pd.read_csv(path)

    # Parse all key numeric columns
    cols = {
        'cal':   'calories',
        'prot':  'protein',
        'fat':   'fat',
        'carb':  'carbohydrate',
        'fiber': 'fiber',
        'sug':   'sugars',
        'na':    'sodium',
        'ca':    'calcium',
        'fe':    'irom',
        'vitc':  'vitamin_c',
        'vitd':  'vitamin_d',
        'vita':  'vitamin_a',
        'vitb12':'vitamin_b12',
        'zn':    'zink',
        'mg':    'magnesium',
        'k':     'potassium',
        'alc':   'alcohol',
    }
    for new_col, src_col in cols.items():
        if src_col in df.columns:
            df[new_col] = df[src_col].apply(parse_num)
        else:
            df[new_col] = 0.0

    df['name'] = df['name'].fillna('').astype(str)
    return df

_DF_CACHE = None

def get_df():
    global _DF_CACHE
    if _DF_CACHE is None:
        _DF_CACHE = load_dataset()
    return _DF_CACHE

def get_filtered_df(usia):
    df = get_df()
    mask = df['name'].apply(lambda n: not is_blacklisted(n, usia))
    return df[mask].copy()

def search_foods(query, usia, limit=20):
    df = get_filtered_df(usia)
    q = query.lower().strip()
    if not q:
        return []
    mask = df['name'].str.lower().str.contains(q, na=False)
    results = df[mask].head(limit)
    return results[['name','cal','prot','fat','carb','fiber']].to_dict('records')

def get_top_foods(nutrient_col, usia, n=5):
    df = get_filtered_df(usia)
    top = df[df[nutrient_col] > 0].nlargest(n, nutrient_col)
    return top[['name', nutrient_col]].to_dict('records')

def get_food_nutrition(name):
    df = get_df()
    row = df[df['name'] == name]
    if row.empty:
        return None
    r = row.iloc[0]
    return {
        'name': r['name'],
        'cal':  r['cal'],
        'prot': r['prot'],
        'fat':  r['fat'],
        'carb': r['carb'],
        'fiber':r['fiber'],
    }
