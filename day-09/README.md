# Day 9: Quotas and network policies

What I built: ...

What it printed: ...

What I learned: ...

![output](output_day9.png)

> How: open Day 9 in your ByteClass classroom and do its 5 steps, all in the browser. Fill the 3 lines above. Upload your screenshot as output_day9.png (that exact name) so the picture line shows it.

---
<details><summary>Only if you use a laptop with Git (not needed in the browser)</summary>

## Learn
- A quota caps what one team can take
- A NetworkPolicy says who may talk to whom
- Only the web app may call the model

## Steps
1. Open your repo folder. Laptop: open Git Bash (Windows) or Terminal (Mac / Linux) and run `cd cbc-internship-k8s-ai` then `git pull`. Colab: in a cell run `!git clone https://github.com/<your-username>/cbc-internship-k8s-ai.git` (first time only), then `%cd cbc-internship-k8s-ai` and `!git pull`; in Colab put `!` before every command below.
2. Make the folder: `mkdir -p day-09` (it is fine if it is already there).
3. Make the file `day-09/quota_policy.py`: in VS Code press File > New File, paste the whole Script above, press Ctrl + S (Mac: Cmd + S) and save it as `day-09/quota_policy.py`. Colab: start a new cell with the line `%%writefile day-09/quota_policy.py`, paste the script under it and run the cell.
4. Run it from the repo folder: `python day-09/quota_policy.py`. Colab: `!python day-09/quota_policy.py`.
5. Read what it prints. No red error? Good. Take a screenshot of the output (Windows: Win + Shift + S, Mac: Cmd + Shift + 4) and save it as `output_day9.png`.
6. Finish `day-09/README.md`: 3 short lines (what you built, what it printed, one thing you learned). Save the screenshot in the same folder as `output_day9.png` and add the line `![output](output_day9.png)`.
7. Save it on GitHub: `git add .` then `git commit -m "Day 9: Quotas and network policies"` then `git push`. (No Git on this computer? On your repo page press Add file > Upload files, drop the files into the right folder and press Commit changes.)
8. Open https://github.com/<your-username>/cbc-internship-k8s-ai/tree/main/day-09 and check your files are there. Copy that address, paste it in the Day 9 box below and press Send. Day 10 opens at once.
9. Stuck? `ModuleNotFoundError` = run `pip install -r requirements.txt`. `python: command not found` = use `python3`. `No such file or directory` / `FileNotFoundError` = you are not in the repo folder: run `cd cbc-internship-k8s-ai` first. Still stuck: ask in the class Q&A with a screenshot.

## Task
Check the your practice shop quota and network policy.

## Run
```
python day-09/quota_policy.py
```

Put your work in this folder, push, and send the folder link in ByteClass.

</details>
