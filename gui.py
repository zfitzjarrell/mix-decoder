import tkinter as tk
from tkinter import ttk, filedialog, scrolledtext, messagebox
import threading
import os
import glob
from analyzer import (
    load_audio, analyze_width, analyze_depth, analyze_clarity_mud, 
    analyze_punch_groove, analyze_warmth_character
)
from reporter import generate_json_report, generate_text_report

class AudioAnalysisApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Mix Decoder")
        self.root.geometry("700x600")
        
        # Variables
        self.mode_var = tk.StringVar(value="full")
        self.input_path_var = tk.StringVar()
        self.output_dir_var = tk.StringVar()
        
        self.create_widgets()
        
    def create_widgets(self):
        # Main Container
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Mode Selection
        mode_frame = ttk.LabelFrame(main_frame, text="Analysis Mode", padding="5")
        mode_frame.pack(fill=tk.X, pady=5)
        
        ttk.Radiobutton(mode_frame, text="Full Track Analysis", variable=self.mode_var, value="full", command=self.update_input_label).pack(side=tk.LEFT, padx=5)
        ttk.Radiobutton(mode_frame, text="Stem Analysis (Batch)", variable=self.mode_var, value="stem", command=self.update_input_label).pack(side=tk.LEFT, padx=5)
        
        # Input Selection
        input_frame = ttk.LabelFrame(main_frame, text="Input Selection", padding="5")
        input_frame.pack(fill=tk.X, pady=5)
        
        self.input_label = ttk.Label(input_frame, text="Select Audio File:")
        self.input_label.pack(side=tk.LEFT, padx=5)
        
        ttk.Entry(input_frame, textvariable=self.input_path_var, width=50).pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)
        ttk.Button(input_frame, text="Browse...", command=self.browse_input).pack(side=tk.LEFT, padx=5)
        
        # Output Selection
        output_frame = ttk.LabelFrame(main_frame, text="Output Directory (Optional)", padding="5")
        output_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(output_frame, text="Save Reports To:").pack(side=tk.LEFT, padx=5)
        ttk.Entry(output_frame, textvariable=self.output_dir_var, width=50).pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)
        ttk.Button(output_frame, text="Browse...", command=self.browse_output).pack(side=tk.LEFT, padx=5)
        
        # Action Area
        action_frame = ttk.Frame(main_frame, padding="5")
        action_frame.pack(fill=tk.X, pady=10)
        
        self.run_btn = ttk.Button(action_frame, text="RUN ANALYSIS", command=self.start_analysis_thread)
        self.run_btn.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        # Results Area
        results_frame = ttk.LabelFrame(main_frame, text="Analysis Results", padding="5")
        results_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        
        self.results_text = scrolledtext.ScrolledText(results_frame, height=15)
        self.results_text.pack(fill=tk.BOTH, expand=True)
        
        # Configure hyperlink tag
        self.results_text.tag_config("hyperlink", foreground="blue", underline=1)
        self.results_text.tag_bind("hyperlink", "<Enter>", lambda e: self.results_text.config(cursor="hand2"))
        self.results_text.tag_bind("hyperlink", "<Leave>", lambda e: self.results_text.config(cursor="arrow"))
        self.results_text.tag_bind("hyperlink", "<Button-1>", self.open_linked_file)
        
    def update_input_label(self):
        if self.mode_var.get() == "full":
            self.input_label.config(text="Select Audio File:")
        else:
            self.input_label.config(text="Select Directory with Stems:")
            
    def browse_input(self):
        if self.mode_var.get() == "full":
            path = filedialog.askopenfilename(filetypes=[("Audio Files", "*.mp3 *.wav *.flac *.aiff"), ("All Files", "*.*")])
        else:
            path = filedialog.askdirectory()
            
        if path:
            self.input_path_var.set(path)
            
    def browse_output(self):
        path = filedialog.askdirectory()
        if path:
            self.output_dir_var.set(path)
            
    def open_linked_file(self, event):
        # Get the index of the mouse click
        index = self.results_text.index(f"@{event.x},{event.y}")
        # Get the tags at that index to find the file path (stored as a tag or text)
        # Simplified: we assume the text clicked IS the path
        try:
            # Find the range of the tag "hyperlink" at the clicked index
            tags = self.results_text.tag_names(index)
            if "hyperlink" in tags:
                # This is tricky with multiple links. 
                # Better approach: Insert text with a specific unique tag for the path, 
                # OR just grab the text range of the 'hyperlink' tag at this index.
                start = self.results_text.index(f"{index} wordstart") # approximation
                # Actually, let's use the 'current' mark which tkinter sets on click
                # But to be robust, let's just use the range of the tag at this index
                range_start = self.results_text.tag_prevrange("hyperlink", f"{index}+1c")
                if range_start:
                    start, end = range_start
                    file_path = self.results_text.get(start, end)
                    if os.path.exists(file_path):
                        os.startfile(file_path)
                    else:
                        messagebox.showerror("Error", f"File not found: {file_path}")
        except Exception as e:
            print(f"Error opening link: {e}")

    def log_link(self, pre_text, path):
        self.results_text.insert(tk.END, pre_text)
        self.results_text.insert(tk.END, path, "hyperlink")
        self.results_text.insert(tk.END, "\n")
        self.results_text.see(tk.END)

    def log(self, message):
        self.results_text.insert(tk.END, message + "\n")
        self.results_text.see(tk.END)
        
    def start_analysis_thread(self):
        # Disable button while running
        self.run_btn.state(['disabled'])
        self.results_text.delete(1.0, tk.END)
        self.log("Starting analysis...")
        
        thread = threading.Thread(target=self.run_analysis)
        thread.daemon = True
        thread.start()
        
    def run_analysis(self):
        try:
            mode = self.mode_var.get()
            input_path = self.input_path_var.get()
            output_dir = self.output_dir_var.get()
            
            if not input_path or not os.path.exists(input_path):
                self.log(f"Error: Invalid input path: {input_path}")
                self.run_btn.state(['!disabled'])
                return
            
            results = {}
            
            if mode == "full":
                self.log(f"Analyzing track: {os.path.basename(input_path)}...")
                metrics = self._analyze_single_file(input_path)
                if metrics:
                    results = {"type": "full_track", "filename": os.path.basename(input_path), "metrics": metrics}
                else:
                    self.log("Analysis failed for file.")
                    
            elif mode == "stem":
                extensions = ['*.wav', '*.mp3', '*.aiff', '*.flac']
                files = []
                for ext in extensions:
                    files.extend(glob.glob(os.path.join(input_path, ext)))
                
                # Limit to 15
                files = files[:15]
                self.log(f"Found {len(files)} files to analyze.")
                
                stem_results = []
                for f in files:
                    self.log(f"Analyzing {os.path.basename(f)}...")
                    metrics = self._analyze_single_file(f)
                    if metrics:
                        stem_results.append({
                            "filename": os.path.basename(f),
                            "metrics": metrics
                        })
                
                results = {"type": "stem_analysis", "stems": stem_results}
            
            # Report Generation
            text_report = generate_text_report(results)
            self.log("\n" + text_report)
            
            if output_dir:
                base_name = "analysis_report"
                if mode == "full":
                    base_name = os.path.splitext(os.path.basename(input_path))[0] + "_report"
                
                # Save Text
                text_path = os.path.join(output_dir, f"{base_name}.txt")
                with open(text_path, 'w') as f:
                    f.write(text_report)
                self.log_link("Text report saved to: ", text_path)
                
                # Save JSON
                json_path = os.path.join(output_dir, f"{base_name}.json")
                generate_json_report(results, json_path)
                self.log_link("JSON report saved to: ", json_path)
                
        except Exception as e:
            self.log(f"Critical Error: {str(e)}")
            import traceback
            self.log(traceback.format_exc())
        finally:
            self.run_btn.state(['!disabled'])
            self.log("Done.")

    def _analyze_single_file(self, file_path):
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

if __name__ == "__main__":
    try:
        root = tk.Tk()
        # Set icon if available (skip for now)
        app = AudioAnalysisApp(root)
        root.mainloop()
    except Exception as e:
        print(f"Failed to launch GUI: {e}")
