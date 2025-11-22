import pstats
from pprint import pprint

def load_profile(filepath):
    stats = pstats.Stats(filepath)
    stats.strip_dirs().sort_stats('cumulative')
    return stats

def normalize_func_key(func):
    filename, _, funcname = func
    return (filename, funcname)

def stats_to_dict(stats):
    data = {}
    for func, (cc, nc, tt, ct, callers) in stats.stats.items():
        key = normalize_func_key(func)
        if key not in data:
            data[key] = {'call_count': 0, 'ncalls': 0, 'tottime': 0, 'cumtime': 0}
        data[key]['call_count'] += cc
        data[key]['ncalls'] += nc
        data[key]['tottime'] += tt
        data[key]['cumtime'] += ct
    return data


def compare_profiles(dict1, dict2):
    all_funcs = set(dict1) | set(dict2)
    diffs = {}

    for func in all_funcs:
        f1 = dict1.get(func, {'call_count': 0, 'ncalls': 0, 'tottime': 0, 'cumtime': 0})
        f2 = dict2.get(func, {'call_count': 0, 'ncalls': 0, 'tottime': 0, 'cumtime': 0})

        diffs[func] = {
            'call_count_diff': f2['call_count'] - f1['call_count'],
            'tottime_diff': f2['tottime'] - f1['tottime'],
            'cumtime_diff': f2['cumtime'] - f1['cumtime'],
        }

    return diffs

def print_top_diffs(diffs, key='cumtime_diff', top_n=10):
    sorted_diffs = sorted(diffs.items(), key=lambda x: abs(x[1][key]), reverse=True)
    print(f"\nTop {top_n} functions by change in {key}:\n")
    for func, changes in sorted_diffs[:top_n]:
        print(f"{func}: {changes}")

# === MAIN ===

# Replace these with your actual .prof file paths
profile_file_1 = 'profile_old.prof'
profile_file_2 = 'profile_new.prof'

# Load and convert
stats1 = load_profile(profile_file_1)
stats2 = load_profile(profile_file_2)

dict1 = stats_to_dict(stats1)
dict2 = stats_to_dict(stats2)

# Compare
diffs = compare_profiles(dict1, dict2)

# Show top diffs (by cumtime, tottime, call count)
print_top_diffs(diffs, key='cumtime_diff', top_n=30)
#print_top_diffs(diffs, key='tottime_diff', top_n=10)
#print_top_diffs(diffs, key='call_count_diff', top_n=10)
