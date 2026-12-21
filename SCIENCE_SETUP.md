# Applied AI in Part 46

The Image grids and convolution lab uses NumPy through the existing science runtime. The other 51 exercises run in the standard Python sandbox. The separate support assistant needs only Python 3.10 or later. See local-applied-ai-lab/README.md. Earlier counts refer to previous releases.

# Deep Learning in Part 45

Three exercises require NumPy through the existing scientific runtime. The other 49 use isolated Python. Follow the package instructions below to enable all courses. For the standalone CPU lab, open local-deep-learning-lab and follow its README. Only NumPy is required there. Earlier counts describe previous releases.

# Machine Learning in Part 44

Five exercises require the scientific runtime, including scikit-learn. The other 47 use isolated Python. Follow the setup below. Use a trusted directory with packages built for /usr/bin/python3 on local storage. Run heavy scikit-learn exercises one at a time on slower machines. The local-machine-learning-lab folder includes separate instructions for training outside CodeQuest. Earlier counts describe previous releases.

# Data Science in Part 43

31 exercises use isolated Python and 21 require the scientific runtime. The full course is readable offline. For execution install the packages below on a supported Linux host. Use a trusted package directory compatible with /usr/bin/python3. If the packages are outside /usr/lib/python3/dist-packages, set CQ_SCIENCE_PACKAGES to the absolute directory containing the package folders and restart CodeQuest. Keep the directory on local storage. A cold Matplotlib font cache can delay the first plot.

Tested with Python 3.13, NumPy 2.2.6, pandas 2.3.3, Matplotlib 3.10.9, SciPy 1.16.3 and scikit-learn 1.7.2. Joblib may warn that it is running serially inside isolation. The historical exercise counts below describe older releases.

# Scientific Python setup — CodeQuest v0.10

The new Data Science and Machine Learning courses are bundled and fully readable offline. Three exercises use the ordinary Python standard library; the other ten need scientific packages in the isolated Linux runner. No packages are downloaded automatically. Native Windows remains read-only/theory/editor mode for code execution. WSL2 and Windows acceptance are still unverified.

## Debian/Ubuntu Linux or WSL2

First follow WINDOWS_SETUP.md for the base runtime. Install trusted distribution packages as the system administrator during initial setup (internet may be needed):

```sh
sudo apt install python3-numpy python3-pandas python3-matplotlib python3-scipy python3-sklearn
```

Then start CodeQuest as an ordinary user, not root. Open Settings → Run connection check. The separate **Optional scientific Python** check must pass. Restart CodeQuest after installing packages, because runtime results are cached for the server session.

## Optional matching wheelhouse

If distribution packages are unavailable, a dedicated trusted virtual environment created by `/usr/bin/python3` may be used. The interpreter version, architecture and native library dependencies must match that system Python. On a compatible connected machine, obtain the required wheels and their dependencies from a trusted package source; copy the wheelhouse to the offline machine. The following commands install from that local directory only:

```sh
/usr/bin/python3 -m venv ~/cq-science-venv
~/cq-science-venv/bin/python -m pip install --no-index --find-links /path/to/wheelhouse numpy pandas matplotlib scipy scikit-learn
export CQ_SCIENCE_PACKAGES="$(~/cq-science-venv/bin/python -c 'import sysconfig; print(sysconfig.get_path("purelib"))')"
python3 app.py --no-browser
```

The environment variable is a trusted operator setting, not a UI or learner-code setting. Use only packages you trust, in a dedicated environment; the server binds selected package trees read-only into the existing sandbox. Do not place private files or custom scripts in those trees. The package list and wheelhouse installation procedure have not been tested on a real Windows/WSL machine. The application does not bundle or redistribute the scientific libraries. Their own licenses apply.

## What is supported

Small arrays and tables, serial scikit-learn models, deterministic text-output tests, CSV passed through standard input, and small in-memory PNG rendering. Examples and reference answers are original. Download sample CSVs from the relevant Coding Lab challenge; the sample input is already filled in. Matplotlib figures are not returned to the browser; download your script and run it locally in a suitable Python environment to inspect the figure. The judge checks printed output and does not enforce algorithm selection or prove visual correctness. No network, host-file access, subprocess execution, or package installations from submitted code. Same-process threads are allowed for scientific libraries; BLAS thread counts are set to one by default. Scientific jobs have a 768 MiB virtual-memory limit, 5-second CPU soft limit, 10-second process timeout, 20-second outer job timeout and the existing 64 KiB per-file output limit. Large datasets, deep learning, GPU workloads and scientific multi-file Workshop execution are not supported in this release. Font cache and serial-joblib warnings may occur. The sandbox has not had an independent security audit: do not run hostile third-party code.

If the dependency check fails, read its error and correct the installation. Do not run CodeQuest as root or weaken its isolation. Ordinary Python and all theory lessons remain available when scientific dependencies are absent.
