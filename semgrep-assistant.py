import argparse
import json
import os
import sys

import requests
from google import genai

# Configuration
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")
PR_NUMBER = os.getenv("PR_NUMBER")
if PR_NUMBER == "null" or not PR_NUMBER:
    PR_NUMBER = None
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GITHUB_REPOSITORY = os.getenv("GITHUB_REPOSITORY") # Format: owner/repo

def get_suggested_fix(check_id, message, file_path, code_content, line_no):
    """Analyzes the semgrep vulnerability and provides a fix using Gemini."""
    if not GEMINI_API_KEY:
        return "GEMINI_API_KEY not set. Cannot provide fix suggestion."

    client = genai.Client(api_key=GEMINI_API_KEY)
    
    prompt = f"""
    You are a helpful assistant that analyzes code vulnerabilities and suggests fixes.
    
    Semgrep Check ID: {check_id}
    Message: {message}
    File Path: {file_path}
    Line Number: {line_no}
    
    Here is the code context from the file:
    ```
    {code_content}
    ```
    
    Please analyze the vulnerability and provide a concise suggested fix in markdown format. 
    Explain why the fix is necessary and show the corrected code.
    """
    
    try:
        response = client.models.generate_content(
            model="gemini-2.0-flash",
            contents=prompt
        )
        return response.text
    except Exception as e:
        return f"Error calling Gemini API: {e}"


def post_pr_comment(body):
    """Posts a comment to the GitHub PR."""
    if not GITHUB_REPOSITORY or not PR_NUMBER:
        print("Missing GITHUB_REPOSITORY or PR_NUMBER. Cannot post comment.")
        return

    url = f"https://api.github.com/repos/{GITHUB_REPOSITORY}/issues/{PR_NUMBER}/comments"
    
    print(f"Posting comment to: {url}")
    headers = {
        "Authorization": f"token {GITHUB_TOKEN}",
        "Accept": "application/vnd.github+json",
    }
    data = {"body": body}
    r = requests.post(url, headers=headers, json=data)
    if r.status_code != 201:
        print(f"Error posting comment: {r.status_code} - {r.text}")
    else:
        print("Comment posted successfully.")


def process_semgrep_json(json_file):
    if not os.path.exists(json_file):
        print(f"Error: {json_file} not found.")
        return

    with open(json_file, "r") as f:
        data = json.load(f)

    results = data.get("results", [])
    errors = data.get("errors", [])
    
    # Summary Statistics
    total_findings = len(results)
    total_errors = len(errors)
    
    summary_body = f"## 🛡️ Semgrep Scan Results\n" \
                   f"- **Total Findings**: {total_findings}\n" \
                   f"- **Scan Errors**: {total_errors}\n"
    
    if total_findings == 0:
        summary_body += "\n✅ No vulnerabilities found by Semgrep."
        if PR_NUMBER:
            post_pr_comment(summary_body)
        print("No findings found in Semgrep JSON.")
        return

    # Post initial summary comment
    if PR_NUMBER:
        post_pr_comment(summary_body)

    print(f"Found {total_findings} issues. Processing with AI...\n")

    for idx, result in enumerate(results):
        check_id = result.get("check_id")
        path = result.get("path")
        line = result.get("start", {}).get("line")
        message = result.get("extra", {}).get("message")
        severity = result.get("extra", {}).get("severity", "UNKNOWN")

        print(f"--- Processing Issue {idx + 1}: {check_id} ---")
        print(f"Location: {path} at line {line}")

        try:
            with open(path, "r") as source_file:
                code_content = source_file.read()
        except Exception as e:
            print(f"Could not read source file {path}: {e}")
            continue

        fix_suggestion = get_suggested_fix(check_id, message, path, code_content, line)
        reference = (
            f"### Find Alert {idx + 1}: `{check_id}`\n"
            f"- **Severity**: `{severity}`\n"
            f"- **Path**: `{path}`\n"
            f"- **Line**: {line}\n"
            f"- **Message**: {message}"
        )
        comment = f"{reference}\n\n#### 🤖 AI Suggested Fix:\n{fix_suggestion}"
        
        print(f"\nAI Suggested Fix for {check_id}:")
        print(fix_suggestion)
        print("-" * 50)
        
        if PR_NUMBER:
            post_pr_comment(comment)
        else:
            print("\nComment body (no PR_NUMBER set):")
            print(comment)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Analyze Semgrep JSON"
    )
    parser.add_argument("json_file", help="Path to the Semgrep JSON output file")

    args = parser.parse_args()
    process_semgrep_json(args.json_file)
