import json
import shutil
import subprocess
import sys
import pandas as pd
from pathlib import Path
from fastapi import FastAPI, File, UploadFile, Form
from fastapi.responses import JSONResponse

app = FastAPI()

BASE_DIR = Path(__file__).resolve().parent
OMR_DIR = BASE_DIR / "OMRChecker"
INPUT_DIR = BASE_DIR / "inputs" / "temp"
OUTPUT_DIR = BASE_DIR / "outputs" / "temp"

INPUT_DIR.mkdir(parents=True, exist_ok=True)
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def clear_directory(directory: Path) -> None:
    directory.mkdir(parents=True, exist_ok=True)
    for item in directory.iterdir():
        if item.is_file() or item.is_symlink():
            item.unlink()
        elif item.is_dir():
            shutil.rmtree(item)

@app.post("/api/v1/grade-sheet")
async def grade_sheet(
    image: UploadFile = File(...),
    answer_key: str = Form(...)
):
    key_data = json.loads(answer_key)
    clear_directory(INPUT_DIR)
    clear_directory(OUTPUT_DIR / "Results")
    file_path = INPUT_DIR / Path(image.filename).name
    
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(image.file, buffer)
        
    subprocess.run([
        sys.executable, "main.py",
        "--inputDir", str(INPUT_DIR),
        "--outputDir", str(OUTPUT_DIR)
    ], cwd=str(OMR_DIR), check=True)
    
    results_dir = OUTPUT_DIR / "Results"
    result_files = sorted(
        results_dir.glob("Results_*.csv"),
        key=lambda path: path.stat().st_mtime,
        reverse=True,
    )
    result_csv = result_files[0] if result_files else None
    
    total_score = 0
    results_dict = {}
    student_number = "Unknown"
    
    if result_csv and result_csv.exists():
        df = pd.read_csv(result_csv)
        if not df.empty:
            row = df.iloc[0]
            student_number = str(row.get("Roll", row.get("file_id", "Unknown")))
            
            for item_num, meta in key_data.items():
                col_name = f"q{item_num}"
                marked = str(row.get(col_name, ""))
                correct_ans = meta.get("correct")
                points = float(meta.get("points", 1.0))
                
                is_correct = (marked == correct_ans)
                if is_correct:
                    total_score += points
                    
                results_dict[item_num] = {
                    "marked": marked,
                    "is_correct": is_correct
                }
                
    file_path.unlink(missing_ok=True)
    
    return JSONResponse(content={
        "status": "success",
        "student_number": student_number,
        "total_score": total_score,
        "results": results_dict
    })