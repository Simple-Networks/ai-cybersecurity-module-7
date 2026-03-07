import argparse
import json
import os
import sys

import requests

# Configuration
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")
PR_NUMBER = os.getenv("PR_NUMBER")

from google import genai
client = genai.Client()

def get_suggested_fix(check_id, message, file_path, code_content, line_no):
    # TODO 
    # Complete a prompt that analyzes the semgrep vunerability and provides a fix
    # Send it to the model and return the response to be added as a PR comment
    # You don't have to use all of the provided parameters
    prompt = f"""
    You are a security expert. I have a Semgrep finding in my code.

    Rule ID: {check_id}
    Issue: {message}
    File Path: {file_path}
    Line Number: {line_no}

    Here is the source code of the file:
    ---
    {code_content}
    ---

    Please provide:
    1. A brief explanation of why this is dangerous.
    2. A fixed code snippet to replace the vulnerable code.
    """

    response = client.models.generate_content(
        model="gemini-3-flash-preview", contents=prompt
    )

    return response.text


def post_pr_comment(body):
    """Posts a comment to the GitHub PR."""
    # https://docs.github.com/en/rest/issues/comments?apiVersion=2022-11-28
    # Update the owner and repo value to yours
    owner = ""
    repo = ""

    url = f"https://api.github.com/repos/{owner}/{repo}/issues/{PR_NUMBER}/comments"
    
    print(f"Posting comment to: {url}")
    headers = {
        "Authorization": f"token {GITHUB_TOKEN}",
        "Accept": "application/vnd.github+json",
    }
    data = {"body": body}
    r = requests.post(url, headers=headers, json=data)
    print(r.text)


def process_semgrep_json(json_file):
    if not os.path.exists(json_file):
        print(f"Error: {json_file} not found.")
        return

    with open(json_file, "r") as f:
        data = json.load(f)

    results = data.get("results", [])

    if not results:
        print("No findings found in Semgrep JSON.")
        return

    print(f"Found {len(results)} issues. Processing with AI...\n")

    for idx, result in enumerate(results):
        check_id = result.get("check_id")
        path = result.get("path")
        line = result.get("start", {}).get("line")
        message = result.get("extra", {}).get("message")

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
            f"### Semgrep Reference\nPath:{path} \nLine: {line} \nMessage:{message}"
        )
        comment = f"{reference}\n\n{fix_suggestion}"
        print("\nAI Suggested Fix:")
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
