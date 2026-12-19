import json
from pathlib import Path
from collections import Counter

# Get project root directory
BASE_DIR = Path(__file__).resolve().parents[1]

DATA_DIR = BASE_DIR / "data" / "raw" / "ipl_json"

print("Searching directory:", DATA_DIR)
print("Directory exists:", DATA_DIR.exists())

json_files = list(DATA_DIR.rglob("*.json"))

print("Total JSON files found:", len(json_files))

valid_files = 0
invalid_files = []
total_deliveries = 0
total_matches = 0

team_counter = Counter()

for file_path in json_files:

    try:
        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        # Validate basic Cricsheet structure
        required_keys = ["meta", "info", "innings"]

        if not all(key in data for key in required_keys):
            invalid_files.append(file_path.name)
            continue

        valid_files += 1
        total_matches += 1

        info = data["info"]

        for team in info.get("teams", []):
            team_counter[team] += 1

        for innings in data["innings"]:
            for over in innings.get("overs", []):
                total_deliveries += len(over.get("deliveries", []))

    except (json.JSONDecodeError, OSError, TypeError) as e:
        invalid_files.append(file_path.name)
        print("Error:", file_path.name, e)

print("\n========== DATASET SUMMARY ==========")
print("Total files:", len(json_files))
print("Valid matches:", valid_files)
print("Invalid files:", len(invalid_files))
print("Total deliveries:", total_deliveries)

print("\nTeams:")
for team, count in team_counter.most_common():
    print(team, ":", count)

print("\nInvalid files:", invalid_files[:10])
