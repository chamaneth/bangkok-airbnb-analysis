#!/bin/bash
# run_all.sh — Run the full pipeline in order
echo "=============================="
echo " Bangkok Airbnb Pipeline"
echo "=============================="

echo ""
echo "Step 1: Ingest & Profile"
python src/ingest.py

echo ""
echo "Step 2: Clean & Standardize"
python src/clean.py

echo ""
echo "Step 3: Exploratory Data Analysis"
python src/eda.py

echo ""
echo "Step 4: Star Schema Model"
python src/model.py

echo ""
echo "Step 5: Statistical Tests"
python src/stats.py

echo ""
echo "=============================="
echo " All done! Check reports/figures/ for charts."
echo "=============================="
