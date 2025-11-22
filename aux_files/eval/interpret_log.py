#!/usr/bin/env python3

from collections import defaultdict
from itertools import product
import re
import argparse
from statistics import mean
import sys
import pandas as pd

# regex patterns to extract relevant information
test_start_pattern = re.compile(r"Executing (\S+) on port")
apg_analysis_pattern = re.compile(r"Executed APG analysis in (\d+\.\d+) seconds")
error_trace_pattern = re.compile(r"Error trace:")
ram_pattern = re.compile(r"used a maximum of (\d+\.\d+) MB of ram")
coverage_pattern = re.compile(r"explored (\d+) path\(s\).*?, executed (\d+) instructions \((\d+) unique\)")
timeout_pattern = re.compile(r"Timed out in (\d+\.\d+) seconds \(")
finished_pattern = re.compile(r"Finished executing .* in (\d+\.\d+) seconds")

# sv-comp
testing_section_timeout_pattern = re.compile(r"sym_exec timed out")
category_pattern = re.compile(r"(MEM-CLEANUP|UNREACH-CALL|MEM-SAFETY)")
verdict_pattern = re.compile(r"(FALSE NEGATIVE|FALSE POSITIVE|TRUE NEGATIVE|TRUE POSITIVE)")
sym_exec_analysis_pattern = re.compile(r"Executed sym_exec analysis in (\d+\.\d+) seconds")

# cgc
apg_pov_pattern = re.compile(r"POV (\d+): (Completed|Timed out|Found)")
gdb_pattern = re.compile(r"Executed GDB run in (\d+\.\d+) seconds")

##########################

def parse_cgc_log_file(log_file):
    test_data = []
    current_test = None
    run_results_section = False

    with open(log_file, 'r') as file:
        for line in file:
            line = line.strip()

            if "RUN RESULTS" in line:
                run_results_section = True
                continue
            elif "TEST RESULTS" in line:
                run_results_section = False
                continue

            test_start_match = test_start_pattern.search(line)
            if test_start_match:
                if current_test:
                    test_data.append(current_test)
                current_test = {
                    "challenge": test_start_match.group(1),
                    "status": "OK",
                    "total time": None,
                    "apg analysis time": None,
                    "gdb time": None,
                    "real time": None,
                    "timeout": False,
                    "ram": [] # stores ram used on each pov
                }

            finished_match = finished_pattern.search(line)
            if finished_match and current_test:
                current_test["total time"] = float(finished_match.group(1))

            if error_trace_pattern.search(line) and current_test:
                current_test["status"] = "ERROR"

            apg_analysis_match = apg_analysis_pattern.search(line)
            if apg_analysis_match and current_test:
                if run_results_section:
                    current_test["real time"] = float(apg_analysis_match.group(1))
                else:
                    current_test["apg analysis time"] = float(apg_analysis_match.group(1))

            gdb_match = gdb_pattern.search(line)
            if gdb_match and current_test:
                current_test["gdb time"] = float(gdb_match.group(1))

            apg_pov_match = apg_pov_pattern.search(line)
            if apg_pov_match and current_test:
                if current_test["status"] not in ["TO_GEN"]:
                    status = apg_pov_match.group(2)
                    if status == "Found":
                        current_test["status"] = "FOUND"
                    elif status == "Completed":
                        current_test["status"] = "OK"

            timeout_match = timeout_pattern.search(line)
            if timeout_match and current_test:
                current_test["status"] = "T/O"
                current_test["timeout"] = True

            ram_match = ram_pattern.search(line)
            if ram_match and current_test:
                current_test["ram"].append(float(ram_match.group(1)))

        if current_test:
            test_data.append(current_test)

    return test_data

def print_cgc_table(test_data):
    # Define columns as (name, width, alignment)
    columns = [
        ("Challenge", 50, ">"),
        ("Status", 10, "^"),
        ("Total Time", 15, "^"),
        ("APG Analysis", 15, "^"),
        ("GDB Time", 15, "^"),
        ("RAM (avg)", 15, "^"),
        ("Timeout", 10, "^"),
        ("Real Time", 15, "^"),
    ]

    def print_border(left, middle, right):
        print(left, end="")
        for i, (_, width, _) in enumerate(columns):
            print("─" * width, end=middle if i < len(columns) - 1 else right)
        print()

    # Top border
    print_border("┌", "┬", "┐")

    # Header row
    print("│", end="")
    for (name, width, align) in columns:
        print(f"{name:{align}{width}}│", end="")
    print()

    # Header separator
    print_border("├", "┼", "┤")

    totals = {
        "errors": 0,
        "ok": 0,
        "found": 0,
        "total time": 0.0,
        "apg analysis time": 0.0,
        "gdb time": 0.0,
        "ram": [],
        "timeouts": 0,
        "real time": 0.0,
    }

    for test in sorted(test_data, key=lambda x: x["challenge"]):
        row = [
            test["challenge"],
            test["status"],
            f"{test['total time']:.1f}" if test["total time"] is not None else "N/A",
            f"{test['apg analysis time']:.1f}" if test["apg analysis time"] is not None else "N/A",
            f"{test['gdb time']:.1f}" if test["gdb time"] is not None else "N/A",
            f"{mean(test['ram']):.1f} MB" if len(test["ram"]) else "N/A",
            "Yes" if test["timeout"] else "No",
            f"{test['real time']:.1f}" if test["real time"] is not None else "N/A",
        ]

        # Print row
        print("│", end="")
        for (col, (name, width, align)) in zip(row, columns):
            print(f"{col:{align}{width}}│", end="")
        print()

        # Totals aggregation
        if test["status"] == "ERROR":
            totals["errors"] += 1
        if len(test["ram"]):
            totals["ram"].append(mean(test["ram"]))
        if test["status"] == "OK":
            totals["ok"] += 1
        elif test["status"] == "FOUND":
            totals["found"] += 1
        totals["total time"] += test["total time"] or 0.0
        totals["apg analysis time"] += test["apg analysis time"] or 0.0
        totals["gdb time"] += test["gdb time"] or 0.0
        totals["real time"] += test["real time"] or 0.0
        if test["timeout"]:
            totals["timeouts"] += 1

    # Totals row separator
    print_border("├", "┼", "┤")

    # Totals row
    totals_ram = f"{mean(totals['ram']):.1f} MB" if totals["ram"] else "N/A"
    totals_row = [
        "Totals (ram is avg)",
        f"{totals['ok']}│{totals['found']}│{totals['errors']}",
        f"{totals['total time']:.1f}",
        f"{totals['apg analysis time']:.1f}",
        f"{totals['gdb time']:.1f}",
        totals_ram,
        str(totals["timeouts"]),
        f"{totals['real time']:.1f}",
    ]

    print("│", end="")
    for (col, (name, width, align)) in zip(totals_row, columns):
        print(f"{col:{align}{width}}│", end="")
    print()
    print_border("└", "┴", "┘")

def create_cgc_csv(test_data, filename):
    with open(filename, 'w') as file:
        file.write("challenge,status,total time,apg analysis time,gdb time,ram,timeout,real time\n")
        for test in test_data:
            test["ram"] = f"{mean(test['ram']):.1f}" if len(test["ram"]) != 0 else "N/A"
            file.write(f"{test['challenge']},{test['status']},{test['total time']:.1f},{test['apg analysis time']:.1f},{test['gdb time']:.1f},{test['ram']},{test['timeout']},{test['real time']:.1f}\n")

##########################

def extract_cgc_test_results(file_path):
    tests = defaultdict(dict)
    with open(file_path, 'r') as f:
        lines = f.readlines()

    current_test = None
    for line in lines:
        if "Executing" in line:
            match = re.search(r'Executing (.*) on port', line)
            if match:
                current_test = match.group(1).strip()
        elif current_test:
            result_match = re.search(r'(Matched|Non-matched)', line.strip())
            if result_match:
                tests[current_test]['verdict'] = line.strip().split(' in ')[0]
            coverage_match = coverage_pattern.search(line.strip())
            if coverage_match:
                pov = apg_pov_pattern.search(line.strip()).group(1)
                paths = coverage_match.group(1)
                instructions = coverage_match.group(2)
                unique_instructions = coverage_match.group(3)
                if instructions != 'N/A':
                    if 'coverage' not in tests[current_test]:
                        tests[current_test]['coverage'] = {}
                    tests[current_test]['coverage'][int(pov)] = f"POV {pov}:: Paths: {paths}, Instructions: {instructions}, Unique: {unique_instructions}"
    return tests

def compare_cgc_logs(file1, file2):
    tests1 = extract_cgc_test_results(file1)
    tests2 = extract_cgc_test_results(file2)

    all_tests = set(tests1.keys()) & set(tests2.keys())

    for test_name in sorted(all_tests):
        all_categories = set(tests1[test_name]) & set(tests2[test_name])
        for category in all_categories:
            res1 = tests1[test_name].get(category)
            res2 = tests2[test_name].get(category)
            if category == 'coverage':
                max_pov = max(max(res1.keys()), max(res2.keys()))
                for i in range(max_pov):
                    if i in res1 and i in res2 and res1[i] != res2[i]:
                        print(f"Difference in coverage of POV {i} for {test_name}:")
                        print(f"\t{file1}: {res1[i]}")
                        print(f"\t{file2}: {res2[i]}\n")
            elif res1 != res2:
                print(f"Difference in {category} for {test_name}:")
                print(f"\t{file1}: {res1}")
                print(f"\t{file2}: {res2}\n")

##########################

categories = ["MEM-SAFETY", "MEM-CLEANUP", "UNREACH-CALL"]
results = ["TRUE POSITIVE", "TRUE NEGATIVE", "FALSE POSITIVE", "FALSE NEGATIVE"]
categories_in_file = []

def parse_svcomp_log_file(log_file):
    test_data = dict()
    current_folder = None
    run_results_section = False

    with open(log_file, 'r') as file:
        for line in file:
            line = line.strip()

            if "RUN RESULTS" in line:
                run_results_section = True
                continue
            elif "TEST RESULTS" in line:
                run_results_section = False
                continue

            test_start_match = test_start_pattern.search(line)
            if test_start_match:
                test_time_out = False # testing section timeout invalidates result (run section timeout is counted as an actual timeout)
                current_folder = test_start_match.group(1).split("/")[0]
                if current_folder not in test_data:
                    test_data[current_folder] = {
                        "total time": 0,
                        "real time": 0,
                        "timeouts": 0,
                        "errors": 0,
                        "ram": [],
                        "paths": [],
                        "instructions": [],
                        "unique instructions": []
                    }
                    for challenge, outcome in product(categories, results):
                        test_data[current_folder][f"{challenge} {outcome}"] = 0

            finished_match = finished_pattern.search(line)
            if finished_match:
                test_data[current_folder]["total time"] += float(finished_match.group(1))

            sym_match = sym_exec_analysis_pattern.search(line)
            if sym_match and run_results_section:
                test_data[current_folder]["real time"] += float(sym_match.group(1))

            sym_timeout_match = testing_section_timeout_pattern.search(line) # testing section timeout
            if sym_timeout_match:
                test_time_out = True
            sym_timeout_match = timeout_pattern.search(line) # run section timeout
            if sym_timeout_match and run_results_section:
                test_data[current_folder]["timeouts"] += 1

            category_match = category_pattern.search(line)
            verdict_match = verdict_pattern.search(line)
            if not test_time_out and category_match and verdict_match and current_folder:                    
                key = f"{category_match.group(1)} {verdict_match.group(1)}"
                test_data[current_folder][key] += 1
                if category_match.group(1) not in categories_in_file:
                    categories_in_file.append(category_match.group(1))                

            if error_trace_pattern.search(line) and current_folder:
                test_data[current_folder]["errors"] += 1

            coverage_match = coverage_pattern.search(line)
            if coverage_match:
                paths = coverage_match.group(1)
                test_data[current_folder]["paths"].append(int(paths))
                instructions = coverage_match.group(2)
                unique_instructions = coverage_match.group(3)
                if instructions != 'N/A':
                    test_data[current_folder]["instructions"].append(int(instructions))
                    test_data[current_folder]["unique instructions"].append(int(unique_instructions))

            ram_match = ram_pattern.search(line)
            if ram_match and current_folder:
                test_data[current_folder]["ram"].append(float(ram_match.group(1)))

    categories_in_file.sort()
    return test_data

def print_svcomp_table(folder_data):
    len_each_result = max(17, sum(len(c) for c in categories_in_file) + len(categories_in_file) * 3 - 1)

    # Header line 1: labels
    if any(categories_in_file):
        print(f"{' '*45}┌{'─' * len_each_result}┬{'─' * len_each_result}┬{'─' * len_each_result}┬{'─' * len_each_result}┐")
        print(f"{' '*45}│{'True Positives':^{len_each_result}}│{'True Negatives':^{len_each_result}}│{'False Positives':^{len_each_result}}│{'False Negatives':^{len_each_result}}│")
        print(f"┌{'─'*30}┬{'─'*13}┼{'─'*len_each_result}┼{'─'*len_each_result}┼{'─'*len_each_result}┼{'─'*len_each_result}┼{'─'*8}┬{'─'*11}┬{'─'*13}┬{'─'*20}┬{'─'*10}┬{'─'*11}┐")
    else:
        print(f"┌{'─'*30}┬{'─'*13}┬{'─'*8}┬{'─'*11}┬{'─'*13}┬{'─'*20}┬{'─'*10}┬{'─'*11}┐")

    # Header line 2
    print(f"│{'Folder':>30}│{'Total Time':^12}", end=' ')
    for _ in range(4):
        for c in categories_in_file:
            if len(categories_in_file) > 1:
                print(f"│ {c} ", end='')
            else:
                print(f"│{c:^{len_each_result}}", end='')
    print("│ Errors │ RAM (avg) │ Paths (avg) │ Instructions (avg) │ Timeouts │ Real Time │")

    # Separator
    if any(categories_in_file):
        print(f"├{'─'*30}┼{'─'*13}┼{'─'*len_each_result}┼{'─'*len_each_result}┼{'─'*len_each_result}┼{'─'*len_each_result}┼{'─'*8}┼{'─'*11}┼{'─'*13}┼{'─'*20}┼{'─'*10}┼{'─'*11}┤")
    else:
        print(f"├{'─'*30}┼{'─'*13}┼{'─'*8}┼{'─'*11}┼{'─'*13}┼{'─'*20}┼{'─'*10}┼{'─'*11}┤")

    # Initialize totals
    totals = {
        "errors": 0,
        "total time": 0.0,
        "real time": 0.0,
        "timeouts": 0,
        "ram": [],
        "paths": [],
        "instructions": [],
        "unique instructions": []
    }
    for result in results:
        for cat in categories_in_file:
            totals[f"{cat} {result}"] = 0

    # Rows
    for folder, data in sorted(folder_data.items()):
        total_time_str = f"{data['total time']:.1f}"
        real_time_str = f"{data['real time']:.1f}"

        print(f"│{folder:>30}│{total_time_str:^12}", end=' ')

        for result in results:
            for cat in categories_in_file:
                key = f"{cat} {result}"
                val = data.get(key, 0)
                totals[key] += val
                if len(categories_in_file) > 1:
                    print(f"│ {val:^{len(cat)}}", end=' ')
                else:
                    print(f"│{val:^{len_each_result-1}}", end=' ')

        totals["errors"] += data.get("errors", 0)
        totals["timeouts"] += data.get("timeouts", 0)
        totals["total time"] += data.get("total time", 0.0)
        totals["real time"] += data.get("real time", 0.0)
        if len(data.get("ram")) != 0:
            totals["ram"].append(mean(data["ram"]))
            data["ram"] = f"{mean(data['ram']):.1f} MB"
        else:
            data["ram"] = "N/A"
        if len(data.get("paths")) != 0:
            totals["paths"].append(mean(data["paths"]))
            data["paths"] = f"{mean(data['paths']):.1f}"
        else:
            data["paths"] = "N/A"
        if len(data.get("instructions")) != 0:
            totals["instructions"].append(mean(data["instructions"]))
            totals["unique instructions"].append(mean(data["unique instructions"]))
            data["instructions"] = f"{mean(data['instructions']):.1f}"
            data["unique instructions"] = f"{mean(data['unique instructions']):.1f}"
        else:
            data["instructions"] = "N/A"
            data["unique instructions"] = "N/A"
        

        print(f"│ {data['errors']:^7}│{data['ram']:^11}│{data['paths']:^13}│{data['instructions'] + ' (' + data['unique instructions'] + ')':^20}│{data['timeouts']:^10}│{real_time_str:^11}│")

    # Final separator
    if any(categories_in_file):
        print(f"├{'─'*30}┼{'─'*13}┼{'─'*len_each_result}┼{'─'*len_each_result}┼{'─'*len_each_result}┼{'─'*len_each_result}┼{'─'*8}┼{'─'*11}┼{'─'*13}┼{'─'*20}┼{'─'*10}┼{'─'*11}┤")
    else:
        print(f"├{'─'*30}┼{'─'*13}┼{'─'*8}┼{'─'*11}┼{'─'*13}┼{'─'*20}┼{'─'*10}┼{'─'*11}┤")

    # Totals line
    print(f"│{'Total (ram & coverage is avg)':>30}│{totals['total time']:^12.1f}", end=' ')

    for result in results:
        for cat in categories_in_file:
            key = f"{cat} {result}"
            val = totals[key]
            if len(categories_in_file) > 1:
                print(f"│ {val:^{len(cat)}}", end=' ')
            else:
                print(f"│{val:^{len_each_result-1}}", end=' ')
    totals["ram"] = f"{mean(totals['ram']):.1f} MB" if len(totals["ram"]) != 0 else "N/A"
    totals["paths"] = f"{mean(totals['paths']):.1f}" if len(totals["paths"]) != 0 else "N/A"
    totals["instructions"] = f"{mean(totals['instructions']):.1f}" if len(totals["instructions"]) != 0 else "N/A"
    totals["unique instructions"] = f"{mean(totals['unique instructions']):.1f}" if len(totals["unique instructions"]) != 0 else "N/A"
    print(f"│ {totals['errors']:^7}│{totals['ram']:^11}│{totals['paths']:^13}│{(totals['instructions'] + ' (' + totals['unique instructions'] + ')'):^20}│{totals['timeouts']:^10}│{totals['real time']:^11.1f}│")

    if any(categories_in_file):
        print(f"└{'─'*30}┴{'─'*13}┴{'─'*len_each_result}┴{'─'*len_each_result}┴{'─'*len_each_result}┴{'─'*len_each_result}┴{'─'*8}┴{'─'*11}┴{'─'*13}┴{'─'*20}┴{'─'*10}┴{'─'*11}┘")
    else:
        print(f"└{'─'*30}┴{'─'*13}┴{'─'*8}┴{'─'*11}┴{'─'*13}┴{'─'*20}┴{'─'*10}┴{'─'*11}┘")

def create_svcomp_csv(folder_data, filename):
    with open(filename, 'w') as file:
        header = ["folder", "total time"]
        for result in results:
            for cat in categories_in_file:
                header.append(f"{cat.lower().replace('-', '_')}_{result.lower().replace(' ', '_')}")
        header.append("errors")
        header.append("ram")
        header.append("timeouts")
        header.append("real time")
        file.write(",".join(header) + "\n")

        for folder, data in folder_data.items():
            total_time = f"{data['total time']:.1f}" if data["total time"] > 0 else "N/A"
            real_time = f"{data['real time']:.1f}" if data['real time'] > 0 else "N/A"
            row = [folder, total_time]
            for result in results:
                for cat in categories_in_file:
                    row.append(str(data.get(f"{cat} {result}", 0)))
            row.append(str(data["errors"]))
            row.append(f"{mean(data['ram']):.1f}" if len(data["ram"]) != 0 else "N/A")
            row.append(str(data["timeouts"]))
            row.append(real_time)
            file.write(",".join(row) + "\n")

##########################

def extract_svcomp_test_results(file_path):
    tests = defaultdict(dict)
    with open(file_path, 'r') as f:
        lines = f.readlines()

    current_test = None
    for line in lines:
        if "Executing" in line:
            match = re.search(r'Executing (.*) on port', line)
            if match:
                current_test = match.group(1).strip()
        elif current_test:
            category_match = re.search(r'^(UNREACH-CALL|MEM-CLEANUP|MEM-SAFETY|.*) (PASSED|FAILED): (.*)$', line.strip())
            if category_match:
                category = category_match.group(1).strip()
                status = category_match.group(2).strip()
                explanation = category_match.group(3).strip()
                tests[current_test][category] = f"{status}: {explanation}"
            coverage_match = coverage_pattern.search(line.strip())
            if coverage_match:
                paths = coverage_match.group(1)
                instructions = coverage_match.group(2)
                unique_instructions = coverage_match.group(3)
                if instructions != 'N/A':
                    tests[current_test]['coverage'] = f"Paths: {paths}, Instructions: {instructions}, Unique: {unique_instructions}"
    return tests

def compare_svcomp_logs(file1, file2):
    tests1 = extract_svcomp_test_results(file1)
    tests2 = extract_svcomp_test_results(file2)

    all_tests = set(tests1.keys()) & set(tests2.keys())

    for test_name in sorted(all_tests):
        all_categories = set(tests1[test_name]) & set(tests2[test_name])
        for category in all_categories:
            res1 = tests1[test_name].get(category)
            res2 = tests2[test_name].get(category)
            if res1 != res2:
                print(f"Difference in {category} for {test_name}:")
                print(f"\t{file1}: {res1}")
                print(f"\t{file2}: {res2}\n")

#########################

def print_plot_data(pattern, log_file, folder):
    times = []
    with open(log_file, 'r') as file:
        in_run = False
        current_folder = None
        for line in file:
            if "RUN RESULTS" in line:
                in_run = True
                continue
            elif "TEST RESULTS" in line:
                in_run = False
                continue
            test_start_match = test_start_pattern.search(line)
            if test_start_match:
                current_folder = test_start_match.group(1).split("/")[0]
            if folder in ["*", current_folder]:
                match = pattern.search(line)
                if match and in_run:
                    times.append(round(float(match.group(1)), 2))
    times.sort()    
    cumulative = list(range(1, len(times) + 1))
    df = pd.DataFrame({"time": times, "cumulative": cumulative})
    df = df.groupby("time", as_index=False)["cumulative"].max()
    df.to_csv(sys.stdout, sep="\t", index=False, header=True, lineterminator="\n")

##########################

def main():
    parser = argparse.ArgumentParser(description="Parse log file and display results in a table.")
    parser.add_argument("--cgc", help="Declare cgc input", type=str,required=False)
    parser.add_argument("--svcomp", help="Declare sv-comp input", type=str, required=False)
    parser.add_argument("-csv", help="Output to specified CSV file", type=str, required=False)
    parser.add_argument(
        "--plot-times",
        nargs="?",
        const=True,
        help="Generate plot data for execution times (run section). Optionally provide a folder name for SV-COMP.",
        type=str,
        required=False
    )
    parser.add_argument("--svcomp-compare", nargs=2, metavar=('log1', 'log2'), help="Compare two SV-COMP logs for per-test differences", required=False)
    parser.add_argument("--cgc-compare", nargs=2, metavar=('log1', 'log2'), help="Compare two CGC logs for per-pov differences", required=False)
    args = parser.parse_args()

    if args.cgc and args.svcomp:
        print("You can use --cgc or --svcomp, but not both")
        exit()
    elif not any([args.cgc, args.svcomp, args.svcomp_compare, args.cgc_compare]):
        parser.print_help()
        exit()

    if args.plot_times:
        args.plot_times = "*" if str(args.plot_times) == "True" else args.plot_times
        if args.cgc:
            print_plot_data(apg_analysis_pattern, args.cgc, "*")
        else:
            print_plot_data(sym_exec_analysis_pattern, args.svcomp, args.plot_times)
    elif args.svcomp_compare:
        compare_svcomp_logs(args.svcomp_compare[0], args.svcomp_compare[1])
    elif args.cgc_compare:
        compare_cgc_logs(args.cgc_compare[0], args.cgc_compare[1])
    elif args.cgc:
        test_data = parse_cgc_log_file(args.cgc)
        if args.csv:
            create_cgc_csv(test_data, args.csv)
        else:
            print_cgc_table(test_data)
    else:
        folder_data = parse_svcomp_log_file(args.svcomp)
        if args.csv:
            create_svcomp_csv(folder_data, args.csv)
        else:
            print_svcomp_table(folder_data)

if __name__ == "__main__":
    try:
        main()
    except UnicodeEncodeError:
        print("Unicode error; try setting your terminal to UTF-8:\nexport PYTHONIOENCODING=utf-8")