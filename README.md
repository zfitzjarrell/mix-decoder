# Mix Decoder - Technical Summary

## 1. What This App Does
This application acts as an automated "Mix Assessor" for audio engineers and producers. It translates subjective musical qualities into concrete, measurable data points.

*   **Analysis Modes**:
    *   **Full Track**: Analyzes a single stereo mixture to assess overall balance, loudness, and spatial characteristics.
    *   **Stem Analysis**: Batches up to 15 individual audio files (stems) to analyze the components of a mix separately.
*   **Key Metrics**:
    *   **Width**: Measures how "wide" or immersive the stereo image is.
    *   **Punch**: Quantifies the impact of transient energy (drums/percussion).
    *   **Dynamic Range**: precise measurement of the difference between peak and average levels.
    *   **Clarity vs. Mud**: Identifies frequency buildups in the lower-mids (200-500Hz) vs. brightness.
    *   **Warmth**: Analyzes high-frequency roll-off to determine vintage vs. modern character.

## 2. How It Does It
The core analysis engine relies on signal processing to extract audio features, which are then mapped to artistic terms through a "translation layer":

| Artistic Term | Technical Metric | Implementation Approach |
| :--- | :--- | :--- |
| **Stereo Width** | **Channel Correlation** | Calculates the statistical correlation coefficient between Left and Right channels. `1.0 - correlation` yields the width score (0=Mono, 1=Wide). |
| **Punch** | **Onset Strength** | Computes a spectral flux detection function (finding sudden rises in energy aka "transients") and calculates the mean strength. |
| **Depth** | **Crest Factor & Flatness** | Compares Peak amplitude to RMS magnitude (Crest Factor) and measures how "noise-like" the spectrum is (Spectral Flatness). |
| **Clarity** | **Spectral Centroid** | Calculates the weighted mean of the frequencies present (center of mass). Higher centroid = brighter/clearer. |
| **Mud** | **Band Energy Ratio** | Isolates the 200Hz–500Hz band using STFT (Short-Time Fourier Transform) and calculates its proportion of the total track energy. |
| **Warmth** | **Spectral Rolloff** | Finds the frequency below which 85% of the signal's energy resides. Lower rolloff = "warmer/darker". |

## 3. Underlying Architecture
The application is built on a modular Python architecture designed for portability and extensibility:

*   **Frontend (GUI)**: Built with **Tkinter**, providing a native Windows interface with file pickers, threading for non-blocking analysis, and interactive clickable results.
*   **Analysis Engine**: Powered by **Librosa** (for feature extraction) and **NumPy** (for vector/matrix operations). This layer is decoupled from the UI, allowing it to run via CLI or GUI.
*   **Data Handling**: Uses **SciPy** for statistical helper functions and custom JSON serialization to handle higher-precision NumPy data types (`float32`, `int64`).
*   **Packaging**: Compiled using **PyInstaller**, which bundles the Python interpreter, all dependencies (including the heavy Librosa/SciPy stack), and the application code into a single, standalone Windows Executable (`.exe`) that requires no external installation.

## 4. Installation & Usage

### For Users (Executable)
1. Go to the **Releases** section of this repository.
2. Download the latest `Mix Decoder.exe`.
3. Run the executable file (no installation required).

### For Developers (Source)
To run or modify the code from source:

1.  **Clone the repository**:
    ```bash
    git clone https://github.com/yourusername/audio-analysis-app.git
    cd audio-analysis-app
    ```

2.  **Create a Virtual Environment**:
    ```bash
    python -m venv venv
    .\venv\Scripts\activate
    ```

3.  **Install Dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

4.  **Run the App**:
    ```bash
    python gui.py
    ```

## 5. Building the Executable
To bundle the application into a standalone `.exe`:

1.  Ensure you have the dependencies installed.
2.  Install PyInstaller: `pip install pyinstaller`
3.  Run the build command:
    ```bash
    pyinstaller AudioAnalysisApp.spec
    ```
4.  The output file will be in the `dist/` directory.
