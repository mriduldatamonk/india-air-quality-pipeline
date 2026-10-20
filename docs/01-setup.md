01 — Local Environment & Git Setup
 
Objective
 
Set up a Python development environment and connect the local project to GitHub.
 
1. Verify Installed Tools
 
Run in PowerShell:
 
python --version
git --version
code --version
 
Verified during setup:
 
- Python 3.12.9
- Git 2.52.0.windows.1
- VS Code 1.141.1
 
2. Create and Activate Virtual Environment
 
From the project root:
 
python -m venv .venv
.\.venv\Scripts\Activate.ps1
 
The "(.venv)" prefix indicates that the virtual environment is active.
 
3. Install Python Dependencies
 
pip install requests python-dotenv duckdb pyarrow
 
Purpose:
 
- "requests": HTTP requests to OpenAQ
- "python-dotenv": Load API credentials from ".env"
- "duckdb": Local SQL validation
- "pyarrow": Parquet processing for future pipeline stages
 
4. Initialize Git
 
git init
git status
 
The project uses the "master" branch.
 
5. Configure Personal Git Identity Locally
 
git config --local user.name "mriduldatamonk"
git config --local user.email "216411063+mriduldatamonk@users.noreply.github.com"
 
Local configuration avoids changing the global Git identity on the computer.
 
6. Connect GitHub Remote
 
Repository:
 
https://github.com/mriduldatamonk/india-air-quality-pipeline
 
git remote add origin https://github.com/mriduldatamonk/india-air-quality-pipeline.git
git remote -v
 
Run "git remote add origin" only for a repository that does not already have an "origin" remote.
 
7. Push to GitHub
 
git push -u origin master
 
The "-u" flag establishes upstream tracking, allowing later pushes with "git push".
 
8. Verify Ignored Files
 
git status
git check-ignore .env data/raw/india_locations.json
 
Verified ignored paths:
 
.env
data/raw/india_locations.json
 
These files must remain excluded from GitHub.
 
Lessons Learned
 
- Git tracks source code and documentation, not virtual environments or secrets.
- A Git author identity can be configured per repository.
- ".gitignore" prevents untracked matching files from being staged.
- GitHub does not automatically preserve terminal commands; reproducible commands should be documented.
 