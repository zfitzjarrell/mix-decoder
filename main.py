import argparse
import os
import sys
import glob
from analyzer import (
    load_audio, analyze_width, analyze_depth, analyze_clarity_mud, 
    analyze_punch_groove, analyze_warmth_character
)
from reporter import generate_json_report, generate_text_report

def analyze_file(file_path):
    print(f"Analyzing {os.path.basename(file_path)}...", file=sys.stderr)
    y, sr = load_audio(file_path)
    if y is None:
        return None

    width = analyze_width(y)
    depth = analyze_depth(y)
    clarity = analyze_clarity_mud(y, sr)
    punch = analyze_punch_groove(y, sr)
    warmth = analyze_warmth_character(y, sr)

    return {
        "width_score": width,
        **depth,
        **clarity,
        **punch,
        **warmth
    }

def main():
    parser = argparse.ArgumentParser(description="Audio Analysis App")
    parser.add_argument("input", help="Input file (Full Track) or Directory (Stem Analysis)")
    parser.add_argument("--mode", choices=["full", "stem"], default="full", help="Analysis mode")
    parser.add_argument("--output", help="Output JSON file path")
    parser.add_argument("--format", choices=["text", "json", "both"], default="text", help="Output format")

    args = parser.parse_args()

    results = {}

    if args.mode == "full":
        if os.path.isfile(args.input):
            metrics = analyze_file(args.input)
            if metrics:
                results = {"type": "full_track", "filename": os.path.basename(args.input), "metrics": metrics}
            else:
                print("Failed to analyze file.")
                return
        else:
            print(f"Error: {args.input} is not a valid file.")
            return

    elif args.mode == "stem":
        if os.path.isdir(args.input):
            files = []
            extensions = ['*.wav', '*.mp3', '*.aiff', '*.flac']
            for ext in extensions:
                files.extend(glob.glob(os.path.join(args.input, ext)))
            
            # Limit to 15 files
            files = files[:15]
            
            stem_results = []
            for f in files:
                metrics = analyze_file(f)
                if metrics:
                    stem_results.append({
                        "filename": os.path.basename(f),
                        "metrics": metrics
                    })
            
            results = {"type": "stem_analysis", "stems": stem_results}
        else:
            print(f"Error: {args.input} is not a valid directory.")
            return

    # Output Generation
    if args.format in ["text", "both"]:
        print(generate_text_report(results))
    
    if args.format in ["json", "both"] or args.output:
        json_out = generate_json_report(results, args.output)
        if args.format == "json":
            print(json_out)

if __name__ == "__main__":
    main()
