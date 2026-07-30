@echo off
echo Starting GriefSync AI...
echo Installing required packages (this might take a moment if it's the first time)...
python -m pip install -r requirements.txt
echo Please wait while the Streamlit server starts.
python -m streamlit run app.py
pause
