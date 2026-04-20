from github import Github
from config import GITHUB_TOKEN, GITHUB_REPO, GITHUB_BRANCH, INBOX_FOLDER_PATH
import datetime

def push_to_github(filename: str, content: str):
    g = Github(GITHUB_TOKEN)
    repo = g.get_repo(GITHUB_REPO)
    
    # Вставляем дату
    today = datetime.datetime.now().strftime("%Y-%m-%d")
    content = content.replace("{{DATE}}", today)
    
    # Формируем безопасное имя файла
    timestamp = datetime.datetime.now().strftime("%H%M%S")
    safe_filename = filename.replace(".md", f"_{timestamp}.md")
    
    # Путь в репозитории
    path = f"{INBOX_FOLDER_PATH}/{safe_filename}"
    
    repo.create_file(
        path=path,
        message=f"Auto-capture: {safe_filename}",
        content=content,
        branch=GITHUB_BRANCH
    )
