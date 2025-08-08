import hashlib
import os
import json

def calculate_file_hash(filepath, algorithm='sha256'):
    """Calculates the hash of a file using the specified algorithm."""
    hash_func = hashlib.new(algorithm)
    try:
        with open(filepath, 'rb') as f:
            while chunk := f.read(8192):  # Read in chunks for efficiency with large files
                hash_func.update(chunk)
        return hash_func.hexdigest()
    except FileNotFoundError:
        return None
    except Exception as e:
        print(f"Error calculating hash for {filepath}: {e}")
        return None

def load_baseline_hashes(baseline_file='file_hashes_baseline.json'):
    """Loads baseline hashes from a JSON file."""
    if os.path.exists(baseline_file):
        with open(baseline_file, 'r') as f:
            return json.load(f)
    return {}

def save_baseline_hashes(hashes, baseline_file='file_hashes_baseline.json'):
    """Saves current hashes as the new baseline to a JSON file."""
    with open(baseline_file, 'w') as f:
        json.dump(hashes, f, indent=4)

def monitor_files(files_to_monitor, baseline_file='file_hashes_baseline.json', algorithm='sha256'):
    """Monitors specified files for changes by comparing current hashes to a baseline."""
    baseline_hashes = load_baseline_hashes(baseline_file)
    current_hashes = {}
    changes_detected = False

    print("Monitoring files for integrity...")

    for filepath in files_to_monitor:
        current_hash = calculate_file_hash(filepath, algorithm)
        current_hashes[filepath] = current_hash

        if filepath not in baseline_hashes:
            print(f"NEW FILE DETECTED: {filepath} - Hash: {current_hash}")
            changes_detected = True
        elif baseline_hashes[filepath] != current_hash:
            print(f"CHANGE DETECTED in {filepath}!")
            print(f"  Old Hash: {baseline_hashes[filepath]}")
            print(f"  New Hash: {current_hash}")
            changes_detected = True
        else:
            print(f"File {filepath} is unchanged.")

    if not baseline_hashes or changes_detected:
        print("\nUpdating baseline hashes...")
        save_baseline_hashes(current_hashes, baseline_file)
    else:
        print("\nNo changes detected. Baseline not updated.")

if __name__ == "__main__":
    # Define the files you want to monitor
    monitored_files = [
        'example.txt',
        'another_file.log',
        # Add more file paths as needed
    ]

    # Create some dummy files for testing if they don't exist
    for f_path in monitored_files:
        if not os.path.exists(f_path):
            with open(f_path, 'w') as f:
                f.write(f"This is the initial content of {f_path}.\n")
            print(f"Created dummy file: {f_path}")

    # Run the monitoring process
    monitor_files(monitored_files)

    # Example of a change: modify a file and re-run to see the detection
    # input("\nPress Enter to modify 'example.txt' and re-run monitoring...")
    # with open('example.txt', 'a') as f:
    #     f.write("Appended new content.\n")
    # print("File 'example.txt' modified.")
    # monitor_files(monitored_files)