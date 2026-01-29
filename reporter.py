import json
import numpy as np

class NumpyEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, np.integer):
            return int(obj)
        if isinstance(obj, np.floating):
            return float(obj)
        if isinstance(obj, np.ndarray):
            return obj.tolist()
        return super(NumpyEncoder, self).default(obj)

def generate_json_report(results, output_path=None):
    """
    Generate a JSON report from the analysis results.
    """
    json_output = json.dumps(results, indent=4, cls=NumpyEncoder)
    if output_path:
        with open(output_path, 'w') as f:
            f.write(json_output)
    return json_output

def generate_text_report(results):
    """
    Generate a human-readable text report from the analysis results.
    """
    report = []
    
    # Check if this is a stem analysis (list of results) or full track (single dict)
    is_stem_analysis = "stems" in results
    
    if is_stem_analysis:
        report.append("=== STEM ANALYSIS REPORT ===")
        report.append(f"Total Stems Analyzed: {len(results['stems'])}")
        report.append("-" * 30)
        
        for stem in results['stems']:
            report.append(f"\nFile: {stem['filename']}")
            report.append(_format_single_track_metrics(stem['metrics']))
    else:
        report.append("=== FULL TRACK ANALYSIS REPORT ===")
        # Handle case where results might be wrapped or flat
        metrics = results.get('metrics', results)
        report.append(_format_single_track_metrics(metrics))

    return "\n".join(report)

def _format_single_track_metrics(metrics):
    """
    Helper to format metrics for a single track.
    """
    lines = []
    
    # Width
    width = metrics.get('width_score', 0)
    width_desc = "Mono" if width < 0.1 else "Narrow" if width < 0.5 else "Wide"
    lines.append(f"Width Score:       {width:.2f} ({width_desc})")
    
    # Punch
    punch = metrics.get('punch_score', 0)
    lines.append(f"Punch Score:       {punch:.2f} (Transient Energy)")
    
    # Dynamic Range
    dr = metrics.get('dynamic_range_db', 0)
    lines.append(f"Dynamic Range:     {dr:.2f} dB")
    
    # Clarity/Mud
    centroid = metrics.get('spectral_centroid_hz', 0)
    mud_ratio = metrics.get('mud_energy_ratio', 0)
    lines.append(f"Spectral Centroid: {centroid:.0f} Hz (Brightness)")
    lines.append(f"Mud Ratio (200-500Hz): {mud_ratio*100:.1f}%")
    
    # Warmth
    rolloff = metrics.get('spectral_rolloff_hz', 0)
    lines.append(f"Spectral Rolloff:  {rolloff:.0f} Hz")
    
    return "\n".join(lines)
